import bpy
import random
import math


# LIMPIAR ESCENA

bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)


# Cielo

world = bpy.context.scene.world
world.use_nodes = True
nodes = world.node_tree.nodes
links = world.node_tree.links
nodes.clear()

bg = nodes.new(type='ShaderNodeBackground')
grad = nodes.new(type='ShaderNodeTexGradient')
coord = nodes.new(type='ShaderNodeTexCoord')
mapping = nodes.new(type='ShaderNodeMapping')
ramp = nodes.new(type='ShaderNodeValToRGB')

ramp.color_ramp.elements[0].color = (0.02, 0.02, 0.08, 1)
ramp.color_ramp.elements[1].color = (0.8, 0.4, 0.2, 1)

links.new(coord.outputs["Generated"], mapping.inputs["Vector"])
links.new(mapping.outputs["Vector"], grad.inputs["Vector"])
links.new(grad.outputs["Fac"], ramp.inputs["Fac"])
links.new(ramp.outputs["Color"], bg.inputs["Color"])

output = nodes.new(type='ShaderNodeOutputWorld')
links.new(bg.outputs["Background"], output.inputs["Surface"])


# MATERIALES

def mat_emision(color, strength):
    m = bpy.data.materials.new("emit")
    m.use_nodes = True
    nodes = m.node_tree.nodes
    nodes.clear()

    e = nodes.new(type='ShaderNodeEmission')
    e.inputs["Color"].default_value = (*color,1)
    e.inputs["Strength"].default_value = strength

    out = nodes.new(type='ShaderNodeOutputMaterial')
    m.node_tree.links.new(e.outputs[0], out.inputs[0])
    return m

def mat_simple(color):
    m = bpy.data.materials.new("mat")
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color,1)
    return m


# CARRETERA

bpy.ops.mesh.primitive_plane_add(size=60, location=(0,0,0))
road = bpy.context.object
road.data.materials.append(mat_simple((0.02,0.02,0.02)))

# líneas carretera
for i in range(-20, 21, 4):
    bpy.ops.mesh.primitive_plane_add(size=0.5, location=(i,0.01,0.01))
    line = bpy.context.object
    line.scale = (0.5, 0.1, 1)
    line.data.materials.append(mat_simple((1,1,1)))


# FAROLES

for x in range(-20, 21, 6):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.05, depth=3, location=(x, 1.5, 1.5))
    poste = bpy.context.object

    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.2, location=(x,1.5,3))
    luz = bpy.context.object
    luz.data.materials.append(mat_emision((1,0.8,0.5), 40))


# AUTOS

class Auto:
    def __init__(self, x):
        self.vel = random.uniform(0.08, 0.15)

        # cuerpo
        bpy.ops.mesh.primitive_cube_add(location=(x,0,0.4))
        self.body = bpy.context.object
        self.body.scale = (1.6, 0.8, 0.4)

        # techo
        bpy.ops.mesh.primitive_cube_add(location=(x,0,0.9))
        self.top = bpy.context.object
        self.top.scale = (0.8, 0.7, 0.4)

        # ruedas
        self.wheels = []
        offsets = [(1,0.6), (-1,0.6), (1,-0.6), (-1,-0.6)]

        for ox, oy in offsets:
            bpy.ops.mesh.primitive_cylinder_add(radius=0.25, depth=0.2,
                location=(x+ox, oy, 0.2))
            w = bpy.context.object
            w.rotation_euler[0] = math.radians(90)
            self.wheels.append(w)

        # faros
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.1, location=(x+1.6,0.3,0.4))
        light = bpy.context.object
        light.data.materials.append(mat_emision((1,1,0.8), 25))

    def update(self):
        self.body.location.x += self.vel
        self.top.location.x += self.vel

        for w in self.wheels:
            w.location.x += self.vel
            w.rotation_euler[1] += self.vel * 3

        if self.body.location.x > 30:
            self.body.location.x = -30
            self.top.location.x = -30
            for w in self.wheels:
                w.location.x = -30

autos = [Auto(random.uniform(-20,20)) for _ in range(6)]


# EDIFICIOS

class Edificio:
    def __init__(self, x, depth, speed):
        self.speed = speed
        h = random.uniform(4, 12)

        bpy.ops.mesh.primitive_cube_add(location=(x, depth, h/2))
        self.obj = bpy.context.object
        self.obj.scale = (2, 2, h)

        # ventanas
        for i in range(30):
            if random.random() > 0.6:
                bpy.ops.mesh.primitive_plane_add(
                    size=0.3,
                    location=(x, depth+0.01, random.uniform(1, h))
                )
                w = bpy.context.object
                w.data.materials.append(mat_emision((1,0.8,0.4), 10))

    def update(self):
        self.obj.location.x += self.speed
        if self.obj.location.x > 30:
            self.obj.location.x = -30

# capas profundidad
edificios = []
for i in range(10):
    edificios.append(Edificio(random.uniform(-30,30), -6, 0.03))
    edificios.append(Edificio(random.uniform(-30,30), -12, 0.015))
    edificios.append(Edificio(random.uniform(-30,30), -18, 0.008))


# CÁMARA

bpy.ops.object.camera_add(location=(0,-15,5))
cam = bpy.context.object
cam.rotation_euler = (math.radians(75), 0, 0)
bpy.context.scene.camera = cam


# LOOP
def handler(scene):
    for a in autos:
        a.update()
    for e in edificios:
        e.update()

bpy.app.handlers.frame_change_pre.clear()
bpy.app.handlers.frame_change_pre.append(handler)