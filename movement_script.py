import asyncio
import omni.usd
from pxr import Sdf

stage = omni.usd.get_context().get_stage()

def set_drive(joint_path, target):
    prim = stage.GetPrimAtPath(joint_path)
    attr = prim.GetAttribute("drive:angular:physics:targetVelocity")
    if not attr:
        attr = prim.CreateAttribute("drive:angular:physics:targetVelocity", Sdf.ValueTypeNames.Float)
    attr.Set(float(target))

async def move_sequence():
    # wheel joint paths
    left = "/create3/left_wheel/RevoluteJoint"
    right = "/create3/right_wheel/RevoluteJoint"

    # forward
    set_drive(left, 500.0)
    set_drive(right, 500.0)
    await asyncio.sleep(10.0)   # drive forward 3 s

    # U-turn (spin in place)
    set_drive(left, -500.0)
    set_drive(right, 500.0)
    await asyncio.sleep(1.8)

    # come back
    set_drive(left, 500.0)
    set_drive(right, 500.0)
    await asyncio.sleep(10.0)

    # stop
    set_drive(left, 0.0)
    set_drive(right, 0.0)
    print("Sequence complete.")

asyncio.ensure_future(move_sequence())
