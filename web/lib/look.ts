// How the statue looks, shared by the page's 3D scenes and scripts/stills.mjs so both show the same thing.
import {
  Box3, DirectionalLight, Group, HemisphereLight, Mesh, MeshStandardMaterial, Sphere,
  type MeshBasicMaterial, type Object3D, type Scene,
} from "three";

/**
 * The scan carries a photograph of the surface and was made to ignore light. Here it reacts to a lamp, because
 * low light across the surface is how carved texts are read. The photograph itself is not changed.
 */
export function dress(object: Object3D) {
  object.traverse((o) => {
    if (!(o instanceof Mesh)) return;
    const from: MeshBasicMaterial = Array.isArray(o.material) ? o.material[0] : o.material;
    if (from.map) from.map.anisotropy = 8;
    o.material = new MeshStandardMaterial({ map: from.map ?? null, color: from.map ? 0xffffff : from.color, roughness: 0.62, metalness: 0 });
    from.dispose();
  });
  return object;
}

/** Middle at zero and radius one, so places on the model keep their numbers when the file is prepared again. */
export function fit(object: Object3D) {
  const ball = new Box3().setFromObject(object, true).getBoundingSphere(new Sphere());
  const group = new Group();
  group.scale.setScalar(1 / ball.radius);
  group.position.copy(ball.center).multiplyScalar(-1 / ball.radius);
  group.add(object);
  return group;
}

export function lights(scene: Scene) {
  scene.add(new HemisphereLight(0xf3fbff, 0x9a8f80, 3.2));
  const lamp = new DirectionalLight(0xfff4e2, 6);
  scene.add(lamp);
  return lamp;
}
