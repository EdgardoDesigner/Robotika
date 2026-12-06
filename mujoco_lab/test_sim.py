import mujoco
import numpy as np

xml = """
<mujoco>
  <worldbody>
    <light pos="0 0 3" dir="0 0 -1"/>
    <geom type="plane" size="2 2 0.1" rgba="0.8 0.9 0.8 1"/>
    <body name="box" pos="0 0 1.0">
      <freejoint/>
      <geom type="box" size="0.1 0.1 0.1" mass="1.0" rgba="0.2 0.6 0.9 1"/>
    </body>
  </worldbody>
</mujoco>
"""

model = mujoco.MjModel.from_xml_string(xml)
data = mujoco.MjData(model)

for _ in range(100):
    mujoco.mj_step(model, data)

print("Posisi akhir box (x, y, z):", data.body("box").xpos.copy())