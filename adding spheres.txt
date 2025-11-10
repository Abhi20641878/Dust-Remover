# Fixed dust spawner: small spheres and clean removal of previous big ones.
import omni.usd
import random
from pxr import UsdGeom, Sdf, Gf

stage = omni.usd.get_context().get_stage()

# Parameters - tune these
DUST_PARENT = "/World/dust_container"
NUM_DUST = 80
DUST_RADIUS = 0.02   # meters (0.02 = 2 cm). Reduce to 0.01 for smaller dust.
AREA_MIN = (-1.0, 0.0, -1.0)
AREA_MAX = ( 1.0, 0.0,  1.0)

# Remove old dust container if present
if stage.GetPrimAtPath(Sdf.Path(DUST_PARENT)):
    print("Removing old dust container...")
    stage.RemovePrim(Sdf.Path(DUST_PARENT))

# Create parent Xform
parent = stage.DefinePrim(DUST_PARENT, "Xform")

def spawn_dust():
    for i in range(NUM_DUST):
        x = random.uniform(AREA_MIN[0], AREA_MAX[0])
        z = random.uniform(AREA_MIN[2], AREA_MAX[2])
        y = AREA_MIN[1] + 0.005  # small lift above floor to avoid z-fighting
        prim_path = f"{DUST_PARENT}/dust_{i:04d}"

        # Define Sphere prim (visual)
        sph = stage.DefinePrim(prim_path, "Sphere")
        UsdGeom.XformCommonAPI(sph).SetTranslate((x, y, z))
        UsdGeom.Sphere(sph).GetRadiusAttr().Set(float(DUST_RADIUS))

        # Make it small and not heavy by setting some physics-ish attributes (optional)
        sph.CreateAttribute("physics:rigidBody:enabled", Sdf.ValueTypeNames.Bool).Set(True)
        sph.CreateAttribute("physics:collision:enabled", Sdf.ValueTypeNames.Bool).Set(True)
        # optionally set a tiny mass if needed by your test
        sph.CreateAttribute("physics:rigidBody:mass", Sdf.ValueTypeNames.Float).Set(0.001)

spawn_dust()
print(f"Spawned {NUM_DUST} dust prims at {DUST_PARENT} with radius {DUST_RADIUS} m")
