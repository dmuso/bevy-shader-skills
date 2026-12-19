# Bevy Shader Skills (Rust + WESL/WGSL)

Coding-agent skills for writing, porting, debugging, and optimizing shaders in native **Bevy 0.20.1 (Rust) + WESL/WGSL** — including a `naga`-validated WESL/WGSL helper library, Bevy starter templates, graphics math references, and a Python 3 bundler/linter CLI.

> **Credit & Attribution:** This repository is a Bevy + WGSL adaptation inspired by and adapted from **[gokayfem/shader-skills](https://github.com/gokayfem/shader-skills)** (originally built for GLSL ES 3.00 / Shadertoy / WebGL2). All graphics math references and helper library concepts are adapted from that project with gratitude under the MIT License.
>
> Gameplay readability and feedback-effect guidance in [`gameplay-readability.md`](skills/bevy-shader-coding/references/gameplay-readability.md) is adapted for Bevy 0.20.1 from ideas in **[ndragun92/gamedev-craft](https://github.com/ndragun92/gamedev-craft)** (MIT License, Copyright (c) 2026 Nemanja Dragun).
>
> The scored visual critique and review loop in [`visual-review-loop.md`](skills/bevy-shader-coding/references/visual-review-loop.md) is adapted for Bevy 0.20.1 from ideas in **[achimala/dream-loop](https://github.com/achimala/dream-loop)** (MIT License, Copyright (c) 2026 Anshu Chimala).

---

## Skill Layout: One Entry Point + Specialists

The skills are split into two layers:

| Layer | Skill | Loaded when |
|---|---|---|
| **Entry point** | [`skills/bevy-shaders/`](skills/bevy-shaders/SKILL.md) | **Always**, for any shader or material work in a Bevy project (`.wesl`, `.wgsl`, `Material`, `Material2d`, `MaterialExtension`, `FullscreenMaterial`, `AsBindGroup`, `ShaderRef`, `ShaderType`, post-processing, custom render passes). Holds the Bevy 0.20.1 ground rules: coordinate systems, origins and axes, WESL imports, material and pass APIs, bind groups and uniform layout, the linear HDR color pipeline, and WGSL portability rules. It routes agents to specialist skills. |
| **Specialist** | [`skills/bevy-shader-coding/`](skills/bevy-shader-coding/SKILL.md) | When the work is procedural: procedural art, SDFs, raymarching, noise, terrain, water, vegetation, buildings, or porting GLSL / Shadertoy. Also holds the gameplay readability guidance (outlines, hit flashes, bloom/emissive tuning, readable VFX). Ships the `wesl/` helper library, starter templates, `wgsl_tools.py`, and the graphics math and readability references. |

More specialist skills can be added under `skills/` and listed in the entry point's routing table.

## What's Included

```
skills/
├── bevy-shaders/
│   └── SKILL.md                                    # Always-loaded entry point: Bevy 0.20.1 ground rules + specialist routing
└── bevy-shader-coding/
    ├── SKILL.md                                    # Specialist skill for procedural shaders and the wesl/ library
    ├── wesl/                                       # 15 naga-validated WESL modules (136 documented functions)
    │   ├── common.wesl                             # Constants, Euclidean mod_f32/v2/v3, rot2, shaping curves
    │   ├── hash.wesl                               # Bit-exact PCG integer hashes (hash11..hash44; no sin hashes)
    │   ├── noise.wesl                              # Value, gradient (with analytic derivs), fBm, ridged, billow, warp, curl, Voronoi
    │   ├── pattern.wesl                            # Box-filtered checker/grid/stripes, hex grids, bricks, Truchet arcs
    │   ├── sdf2d.wesl                              # 11 exact 2D SDF primitives
    │   ├── sdf3d.wesl                              # 15 3D SDF primitives (@exact / @bound)
    │   ├── operators.wesl                          # Boolean CSG, smooth blends, material-preserving min, onion, extrude, revolve
    │   ├── domain.wesl                             # Infinite/limited/polar repetition, mirror, twist, bend
    │   ├── raymarch.wesl                           # Analytic ray-sphere/plane/box, sphere tracing, tetrahedral normals, soft shadow, AO
    │   ├── camera.wesl                             # Bevy Y-down UV -> +Y-up conversion, look-at basis, pinhole rays
    │   ├── lighting.wesl                           # Cook-Torrance GGX PBR, Schlick Fresnel, wrap diffuse, hemisphere, translucency, rim
    │   ├── color.wesl                              # Linear/sRGB, IQ cosine palettes, HSV, AgX & ACES tonemapping, TPDF dither
    │   ├── atmosphere.wesl                         # Rayleigh/Mie phase, sky gradient, exponential & height fog
    │   ├── water.wesl                              # Gerstner waves, Beer-Lambert absorption, water Fresnel, foam masks
    │   └── debug.wesl                              # SDF iso-contours, normal RGB, golden-ratio IDs, step-count heatmaps
    ├── templates/                                  # Idiomatic Bevy 0.20 Rust + WESL starters (16-byte aligned uniforms)
    │   ├── material_2d/                            # Custom Material2d (2D SDF + anti-aliasing)
    │   ├── material_3d/                            # Custom 3D Material (world-space fBm + linear HDR PBR)
    │   └── fullscreen_raymarch/                    # FullscreenMaterial raymarching canvas (Bevy equivalent of Shadertoy)
    ├── references/                                 # 24 guides: Bevy integration, WGSL porting cheatsheet, library index + 21 graphics math, readability, and review guides
    │   ├── gameplay-readability.md                 # Gameplay readability: colour roles, emissive/Bloom/Hdr, hit & feedback VFX, A/B checks
    │   ├── visual-review-loop.md                   # Scored visual critique against a target image, Bevy screenshot capture, exit/stall rules
    └── scripts/
        └── wgsl_tools.py                           # Python 3 stdlib CLI: list, search, bundle, check (+ naga), index
docs/
└── evaluations.md                                  # Trigger prompts and expected skill-loading behaviour
scripts/
└── check_skills.py                                 # Python 3 stdlib packaging check for every folder under skills/
```


## Bevy Version

Targets **Bevy 0.20.1**. Bevy 0.20 replaced the `naga_oil` preprocessor with [WESL](https://wesl-lang.dev): shader assets are `.wesl`, imports are `import ...;` statements, `#define_import_path` is gone, and engine module paths changed (for example `bevy_pbr::render::forward_io::VertexOutput` and `bevy_sprite_render::mesh2d::vertex_output::VertexOutput`). `ShaderRef` lives in `bevy::shader`, and `Material2d` lives in `bevy::sprite_render`. Bevy 0.20 also adds `FullscreenMaterial` for fullscreen passes. Plain `.wgsl` without preprocessor directives still loads, which is what `wgsl_tools.py bundle` emits.

To use the library, copy the `wesl/` folder from the `bevy-shader-coding` skill to `assets/shaders/bevy_shader_coding/` in your Bevy project and import from shaders in `assets/shaders/` with `import super::bevy_shader_coding::<module>::{...};`. See [references/bevy-shader-integration.md](skills/bevy-shader-coding/references/bevy-shader-integration.md).

---

## Key Differences from Original GLSL / Shadertoy Skill

| Area | Original (`gokayfem/shader-skills`) | This Repo (`bevy-shader-skills`) |
|---|---|---|
| **Language & Runtime** | GLSL ES 3.00 / Shadertoy (`mainImage`) / WebGL2 | **WESL/WGSL** / **Bevy 0.20.1 (Rust)** / `wgpu` 30 & `naga` |
| **Module System** | Custom GLSL dependency inliner | Bevy 0.20 **WESL** imports (`import super::bevy_shader_coding::<module>::...;`) + standalone bundler |
| **Uniforms & Time** | `iTime`, `iResolution`, `iFrame` | `globals.time`, `view.world_position`, 16-byte aligned `AsBindGroup`/`ShaderType` uniforms |
| **Color Pipeline** | Manual tonemap + `linearToSrgb` in fragment shader | **Linear HDR output** by default (lets Bevy's Camera `Tonemapping` & bloom work without double-tonemapping) |
| **Coordinates** | Bottom-left `fragCoord` (+Y up) | Bevy top-left UVs (+Y down) with `uv_bevy_y_up()` helper + right-handed +Y up 3D world |
| **WGSL Strictness** | GLSL overloading, `mod()`, `? :`, mutable params | Distinct typed names, Euclidean `mod_f32/v2/v3`, `select(f, t, c)`, immutable params, uniform control flow |
| **Validation** | `glsl_tools.py` + `glslangValidator` | `wgsl_tools.py` (GLSL/naga_oil/pre-0.20 leftover linter, alignment hints, bundler) + **`naga` CLI** compiler validation |

---

## Installing & Using with Coding Agents

### Copy the skills into any Bevy project

Copy everything under `skills/` straight into your project's skills directory. Each skill folder is self-contained: its scripts and references resolve relative to the skill's own folder, so nothing depends on this repository's layout or on the directory you run commands from.

```sh
# Claude Code
mkdir -p .claude/skills && cp -R path/to/bevy-shader-skills/skills/* .claude/skills/

# Cursor
mkdir -p .cursor/skills && cp -R path/to/bevy-shader-skills/skills/* .cursor/skills/

# Codex / Agent Skills standard
mkdir -p .agents/skills && cp -R path/to/bevy-shader-skills/skills/* .agents/skills/
```

Copy **all** of the skill folders, so the `bevy-shaders` entry point and every specialist it routes to (currently `bevy-shader-coding`) sit side by side. If your agent loads skills from a user-level directory instead, copy the folders there.

To make sure the entry point is always loaded for shader work, you can add a line to your project's agent instructions (for example `CLAUDE.md` or `.cursor/rules/`) such as: "Before working on any shader or material code, load the `bevy-shaders` skill."

### Using the CLI Tool (`wgsl_tools.py`)

Requires only **Python 3** (standard library). Install `naga-cli` (`cargo install naga-cli`) for full WGSL compiler validation.

Run it from the `bevy-shader-coding` skill folder (for example `.claude/skills/bevy-shader-coding/`), or call it by path from anywhere.

```bash
cd .claude/skills/bevy-shader-coding

# List all 15 modules and 136 library functions
python3 scripts/wgsl_tools.py list

# Search functions and references
python3 scripts/wgsl_tools.py search voronoi
python3 scripts/wgsl_tools.py search water fresnel

# Bundle a shader that imports library modules into a single standalone plain WGSL asset
python3 scripts/wgsl_tools.py bundle templates/fullscreen_raymarch/fullscreen_raymarch.wesl -o out.wgsl

# Lint all library modules and templates (and validate with naga if installed)
python3 scripts/wgsl_tools.py check --require-naga

# Verify references/library-index.md is up to date
python3 scripts/wgsl_tools.py index --check
```

### Checking Skill Packaging (`scripts/check_skills.py`)

From the repository root, `python3 scripts/check_skills.py` checks every folder under `skills/`: `SKILL.md` exists, the frontmatter parses, `name` matches the folder name, `description` is present, unique, and at most 1024 characters, and no upstream-repository references appear inside `skills/`.

### Checking Skill Triggers (`docs/evaluations.md`)

[docs/evaluations.md](docs/evaluations.md) lists manual trigger prompts and the expected loading behaviour: `bevy-shaders` loads for any shader or material task, `bevy-shader-coding` joins it for procedural, math, and gameplay-readability work, and non-shader Bevy/ECS tasks load neither.

---

## License

MIT License — see [LICENSE](LICENSE). Includes attribution to the original [gokayfem/shader-skills](https://github.com/gokayfem/shader-skills) repository, to [ndragun92/gamedev-craft](https://github.com/ndragun92/gamedev-craft) (MIT License), and to [achimala/dream-loop](https://github.com/achimala/dream-loop) (MIT License).
