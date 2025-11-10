# --- DUST CLEANING MONITOR SCRIPT ---
# Removes nearby dust spheres when the robot passes over them.

import asyncio
import omni.usd
from pxr import Sdf, UsdGeom

stage = omni.usd.get_context().get_stage()

# paths and parameters
DUST_PARENT = "/World/dust_container"
ROBOT_PRIM = "/create3/base_link"   # main robot body or cleaning brush prim
CLEAN_RADIUS = 0.12                 # meters — how close to count as cleaned
CHECK_INTERVAL = 0.05               # seconds between checks

async def clean_monitor():
    """Continuously checks distance between robot and each dust sphere, removes when close."""
    dust_parent = stage.GetPrimAtPath(DUST_PARENT)
    robot_prim = stage.GetPrimAtPath(ROBOT_PRIM)
    if not (dust_parent and robot_prim):
        print("⚠️ Could not find dust container or robot prim.")
        return

    cleaned = 0
    dust_prims = [p for p in stage.Traverse() if p.GetPath().pathString.startswith(DUST_PARENT + "/dust_")]

    print(f"🧹 Cleaning monitor started for {len(dust_prims)} dust particles.")
    cache = UsdGeom.XformCache()

    while True:
        cache.Clear()  # update transforms
        robot_pos = cache.GetLocalToWorldTransform(robot_prim).ExtractTranslation()
        robot_xy = (robot_pos[0], robot_pos[2])

        # check each dust particle
        for prim in list(dust_prims):
            if not stage.GetPrimAtPath(prim.GetPath()):
                # already deleted
                dust_prims.remove(prim)
                continue
            dust_pos = cache.GetLocalToWorldTransform(prim).ExtractTranslation()
            dx = robot_xy[0] - dust_pos[0]
            dz = robot_xy[1] - dust_pos[2]
            dist = (dx*dx + dz*dz) ** 0.5
            if dist < CLEAN_RADIUS:
                # delete the dust prim
                stage.RemovePrim(prim.GetPath())
                dust_prims.remove(prim)
                cleaned += 1
                print(f"✅ Cleaned dust #{cleaned} ({len(dust_prims)} remaining)")
        if not dust_prims:
            print("🎉 All dust cleaned!")
            break

        await asyncio.sleep(CHECK_INTERVAL)

# Run monitor in background
asyncio.ensure_future(clean_monitor())
print("🧹 Cleaning monitor loaded — press Play ▶️ to start simulation.")
