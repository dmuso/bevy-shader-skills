//! Starter Bevy 0.15/0.16 fullscreen procedural raymarching canvas (the Bevy equivalent of Shadertoy).
//! Uses a fullscreen Material2d quad so it requires zero render-graph boilerplate while supporting
//! hot-reloading, custom uniforms, and Bevy's native HDR + AgX tonemapping pipeline.

use bevy::{
    prelude::*,
    reflect::TypePath,
    render::render_resource::{AsBindGroup, ShaderRef, ShaderType},
    sprite::{Material2d, Material2dPlugin},
};

pub const SHADER_ASSET_PATH: &str = "shaders/fullscreen_raymarch.wgsl";

#[derive(Clone, Copy, Debug, ShaderType)]
pub struct RaymarchParams {
    pub resolution: Vec2, // 8 bytes
    pub focal: f32,       // 4 bytes
    pub debug_mode: u32,  // 4 bytes -> 16 bytes aligned
}

#[derive(Asset, TypePath, AsBindGroup, Debug, Clone)]
pub struct FullscreenRaymarchMaterial {
    #[uniform(0)]
    pub params: RaymarchParams,
}

impl Material2d for FullscreenRaymarchMaterial {
    fn fragment_shader() -> ShaderRef {
        SHADER_ASSET_PATH.into()
    }
}

#[derive(Component)]
struct FullscreenQuad;

pub fn plugin(app: &mut App) {
    app.add_plugins(Material2dPlugin::<FullscreenRaymarchMaterial>::default())
        .add_systems(Startup, setup)
        .add_systems(Update, fit_quad_to_window);
}

fn setup(
    mut commands: Commands,
    mut meshes: ResMut<Assets<Mesh>>,
    mut materials: ResMut<Assets<FullscreenRaymarchMaterial>>,
) {
    commands.spawn(Camera2d);
    commands.spawn((
        FullscreenQuad,
        Mesh2d(meshes.add(Rectangle::new(1.0, 1.0))),
        MeshMaterial2d(materials.add(FullscreenRaymarchMaterial {
            params: RaymarchParams {
                resolution: Vec2::new(1280.0, 720.0),
                focal: 1.8,
                debug_mode: 0,
            },
        })),
    ));
}

fn fit_quad_to_window(
    windows: Query<&Window>,
    mut quad_q: Query<&mut Transform, With<FullscreenQuad>>,
    mut materials: ResMut<Assets<FullscreenRaymarchMaterial>>,
) {
    let Ok(window) = windows.single() else { return };
    let res = Vec2::new(window.width(), window.height());
    for mut transform in &mut quad_q {
        transform.scale = Vec3::new(res.x, res.y, 1.0);
    }
    for (_, mat) in materials.iter_mut() {
        mat.params.resolution = res;
    }
}
