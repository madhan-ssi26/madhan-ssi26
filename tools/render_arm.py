"""Renders the 3D robot loop in the profile README: a Franka Panda doing a scripted pick-and-place
in MuJoCo, restyled with neon materials, coloured lights and an orbiting camera.

Run it with the environment of https://github.com/madhan-ssi26/robo-shiftbench, which provides the
tabletop scene, the controller and the scripted expert:

    cd robo-shiftbench && uv run python ../madhan-ssi26/tools/render_arm.py

The HUD numbers are read from the simulation at every frame.
"""

from __future__ import annotations

import math
from pathlib import Path

import mujoco
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

import shiftbench.envs.env as env_module
from shiftbench.envs.scene import CUBE_HALF, N_DISTRACTORS, PAD_RADIUS, PARKED, TCP_OFFSET, panda_xml_path

OUT = Path(__file__).resolve().parent.parent / "assets" / "arm.webp"
WIDTH, HEIGHT = 960, 400
MAGENTA, CYAN, YELLOW = (1.0, 0.16, 0.43), (0.02, 0.85, 0.91), (0.98, 0.94, 0.01)


def neon_model(image_size: int = 96) -> mujoco.MjModel:
    """Same bodies, joints and names as shiftbench's scene, with a different look."""
    spec = mujoco.MjSpec.from_file(panda_xml_path())
    spec.option.timestep = 0.002
    spec.visual.global_.offwidth, spec.visual.global_.offheight = 1280, 720
    spec.visual.headlight.ambient = [0.22, 0.18, 0.32]
    spec.visual.headlight.diffuse = [0.42, 0.38, 0.52]
    spec.visual.headlight.specular = [0.1, 0.1, 0.1]
    spec.visual.quality.shadowsize = 4096
    spec.visual.rgba.haze = [0.03, 0.01, 0.08, 1]

    spec.add_texture(
        name="sky", type=mujoco.mjtTexture.mjTEXTURE_SKYBOX, builtin=mujoco.mjtBuiltin.mjBUILTIN_GRADIENT,
        width=256, height=1536, rgb1=[0.20, 0.04, 0.40], rgb2=[0.02, 0.0, 0.06],
    )  # fmt: skip
    spec.add_texture(
        name="grid", type=mujoco.mjtTexture.mjTEXTURE_2D, builtin=mujoco.mjtBuiltin.mjBUILTIN_CHECKER,
        mark=mujoco.mjtMark.mjMARK_EDGE, width=40, height=40,
        rgb1=[0.07, 0.025, 0.17], rgb2=[0.07, 0.025, 0.17], markrgb=list(MAGENTA),
    )  # fmt: skip
    floor = spec.add_material(name="grid", reflectance=0.3, texuniform=True, texrepeat=[8, 8], emission=0.6)
    floor.textures[mujoco.mjtTextureRole.mjTEXROLE_RGB] = "grid"
    spec.add_material(name="neon_cube", rgba=[*MAGENTA, 1], emission=0.9)
    spec.add_material(name="neon_pad", rgba=[*CYAN, 1], emission=1.0)

    # robot: gunmetal shell with cyan accents
    for name, rgba, emission in (
        ("white", (0.40, 0.42, 0.52, 1), 0.0), ("off_white", (0.46, 0.48, 0.58, 1), 0.0),
        ("black", (0.10, 0.10, 0.16, 1), 0.0), ("light_blue", (*CYAN, 1), 0.8), ("green", (*YELLOW, 1), 0.8),
    ):  # fmt: skip
        material = spec.material(name)
        material.rgba = rgba
        material.emission = emission
        material.specular, material.shininess = 0.9, 0.7

    world = spec.worldbody
    world.add_light(name="key", pos=[-0.3, -1.2, 1.4], dir=[0.5, 0.8, -0.9], diffuse=[0.95, 0.15, 0.45], specular=[0.9, 0.2, 0.5])
    world.add_light(name="rim", pos=[1.4, 1.1, 1.2], dir=[-0.7, -0.7, -0.7], diffuse=[0.05, 0.75, 0.85], specular=[0.1, 0.8, 0.9])
    spec.light("top").diffuse = [0.22, 0.18, 0.32]  # the Panda model ships with a white top light
    world.add_geom(
        name="floor", type=mujoco.mjtGeom.mjGEOM_PLANE, size=[0, 0, 0.05], material="grid",
        friction=[1.0, 0.01, 0.001],
    )  # fmt: skip

    def free_box(name: str, half: float, material: str | None = None, rgba=(0.3, 0.3, 0.3, 1), mass: float = 0.05):
        body = world.add_body(name=name, pos=PARKED)
        body.add_freejoint(name=f"{name}_joint")
        kwargs = {"material": material} if material else {"rgba": rgba}
        body.add_geom(
            name=f"{name}_geom", type=mujoco.mjtGeom.mjGEOM_BOX, size=[half] * 3, mass=mass,
            friction=[1.0, 0.01, 0.001], condim=4, solref=[0.005, 1.0], **kwargs,
        )  # fmt: skip

    free_box("cube", CUBE_HALF, "neon_cube")
    free_box("base_cube", CUBE_HALF * 1.25, mass=0.2)
    for i in range(N_DISTRACTORS):
        free_box(f"distractor{i}", 0.018 + 0.004 * i)
    for i in range(2):
        pad = world.add_body(name=f"pad{i}", pos=PARKED, mocap=True)
        pad.add_geom(
            name=f"pad{i}_geom", type=mujoco.mjtGeom.mjGEOM_CYLINDER, size=[PAD_RADIUS, 0.001, 0],
            material="neon_pad", contype=0, conaffinity=0,
        )  # fmt: skip
    hand = spec.body("hand")
    hand.add_site(name="tcp", pos=TCP_OFFSET, size=[0.005] * 3, rgba=[0, 0, 0, 0])
    hand.add_camera(name="wrist", pos=[0.075, 0, 0.0], fovy=70)
    world.add_body(name="front_target", pos=[0.45, 0, 0.1])
    world.add_camera(name="front", pos=[1.25, 0.0, 0.62], fovy=42, mode=mujoco.mjtCamLight.mjCAMLIGHT_TARGETBODY, targetbody="front_target")
    return spec.compile()


def post_process(rgb: np.ndarray) -> np.ndarray:
    """Bloom, chromatic aberration, scanlines and a vignette."""
    img = rgb.astype(np.float32) / 255.0
    bright = np.clip(img - 0.72, 0, 1)
    bloom = ndimage.gaussian_filter(bright, sigma=(9, 9, 0)) * 2.6 + ndimage.gaussian_filter(bright, sigma=(3, 3, 0)) * 1.2
    img = np.clip(img * 1.08 + bloom, 0, 1)
    img[:, 2:, 0] = img[:, :-2, 0]  # red channel shifted right
    img[:, :-2, 2] = img[:, 2:, 2]  # blue channel shifted left
    img[1::3] *= 0.86
    h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    vignette = 1 - 0.32 * (((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2) ** 1.2 / 2
    return (np.clip(img * vignette[..., None], 0, 1) * 255).astype(np.uint8)


def hud(frame: np.ndarray, lines_left: list[str], lines_right: list[str], progress: float) -> Image.Image:
    image = Image.fromarray(frame)
    draw = ImageDraw.Draw(image, "RGBA")
    try:
        font = ImageFont.truetype("consola.ttf", 17)
        small = ImageFont.truetype("consola.ttf", 14)
    except OSError:
        font = small = ImageFont.load_default()
    cyan, yellow, dim = (5, 217, 232, 255), (249, 240, 2, 255), (150, 165, 200, 255)
    draw.text((22, 16), lines_left[0], font=font, fill=cyan)
    for i, line in enumerate(lines_left[1:]):
        draw.text((22, 42 + 20 * i), line, font=small, fill=dim)
    for i, line in enumerate(lines_right):
        width = draw.textlength(line, font=small)
        draw.text((WIDTH - 22 - width, 18 + 20 * i), line, font=small, fill=yellow if i == 0 else dim)
    for x0, y0, dx, dy in ((10, 10, 1, 1), (WIDTH - 10, 10, -1, 1), (10, HEIGHT - 10, 1, -1), (WIDTH - 10, HEIGHT - 10, -1, -1)):
        draw.line([(x0, y0 + 26 * dy), (x0, y0), (x0 + 26 * dx, y0)], fill=(255, 42, 109, 255), width=2)
    draw.rectangle([22, HEIGHT - 24, WIDTH - 22, HEIGHT - 21], fill=(255, 255, 255, 40))
    draw.rectangle([22, HEIGHT - 24, 22 + (WIDTH - 44) * progress, HEIGHT - 21], fill=(255, 42, 109, 255))
    return image


def main(seed: int = 3, settle_steps: int = 22) -> None:
    env_module.build_model = neon_model
    env = env_module.TabletopEnv("pick_place", render=False)
    renderer = mujoco.Renderer(env.model, HEIGHT, WIDTH)
    camera = mujoco.MjvCamera()
    camera.lookat[:] = [0.36, 0.0, 0.30]
    camera.distance = 1.38

    env.reset(seed)
    home = env.tcp_pos
    expert = env.task.expert(env, env.rng)
    stages = ("APPROACH", "DESCEND", "GRASP", "LIFT", "TRANSFER", "LOWER", "RELEASE", "RETREAT", "RETREAT")
    states = []

    def capture(stage: str, done: bool) -> None:
        states.append((env.data.qpos.copy(), env.data.mocap_pos.copy(), stage, env.tcp_pos, env.finger_opening, done))

    capture(stages[0], False)
    done = success = False
    while not done:
        obs, success, done = env.step(expert.act())
        capture(stages[min(expert.i, len(stages) - 1)], success)
    assert success, "the scripted expert failed on this seed; pick another"
    for _ in range(settle_steps):  # drive back to the start pose so the loop closes on the robot
        env.step(np.append(home, 0.0))
        capture("RESET", True)

    frames = []
    n = len(states)
    for i, (qpos, mocap, stage, tcp, opening, placed) in enumerate(states):
        env.data.qpos[:] = qpos
        env.data.mocap_pos[:] = mocap
        mujoco.mj_forward(env.model, env.data)
        phase = 2 * math.pi * i / n
        camera.azimuth = 118 + 40 * math.sin(phase)
        camera.elevation = -14 - 5 * math.cos(phase)
        renderer.update_scene(env.data, camera=camera)
        frame = post_process(renderer.render())
        left = [
            "SIM://MUJOCO  FRANKA PANDA",
            f"TASK   pick_place  (scripted expert, seed {seed})",
            f"STAGE  {stage}",
        ]
        right = [
            "PLACED" if placed else "RUNNING",
            f"TCP  {tcp[0]:+.3f} {tcp[1]:+.3f} {tcp[2]:+.3f} m",
            f"GRIP {1000 * opening:5.1f} mm",
            f"T    {i * 0.1:4.1f} s",
        ]
        frames.append(hud(frame, left, right, (i + 1) / n))
    OUT.parent.mkdir(exist_ok=True)
    frames[0].save(OUT, save_all=True, append_images=frames[1:], duration=100, loop=0, quality=72, method=4)
    for k in (4, 2):
        frames[len(frames) // k].save(OUT.with_name(f"_arm_preview{k}.png"))
    print(f"{OUT}: {n} frames, {OUT.stat().st_size / 2**20:.1f} MB")


if __name__ == "__main__":
    main()
