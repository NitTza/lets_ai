"""
Interactive benzene (C6H6) visualization without external Python libs.
The script writes a self-contained HTML (uses Three.js from CDN) and opens it.

Run:
    python benzene_viz.py
"""

import tempfile
import webbrowser
from pathlib import Path


HTML = r"""<!DOCTYPE html>
<html lang="he">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>מולקולת בנזן - הדמיה אינטראקטיבית</title>
  <style>
    html, body { margin: 0; height: 100%; overflow: hidden; background: #0d1117; color: #e6edf3; font-family: "Segoe UI", sans-serif; }
    #info {
      position: absolute; top: 12px; left: 12px; padding: 10px 12px;
      background: rgba(0,0,0,0.4); border: 1px solid #30363d; border-radius: 8px;
      box-shadow: 0 8px 30px rgba(0,0,0,0.35); backdrop-filter: blur(6px);
      z-index: 5;
    }
    #canvas { width: 100%; height: 100%; display: block; }
    button { cursor: pointer; }
  </style>
</head>
<body>
  <div id="info">
    <div><strong>מולקולת בנזן (C₆H₆)</strong></div>
    <div>גרור עם העכבר לסיבוב, גלגל לזום, לחיצה ימנית להזזה.</div>
    <div>החלף מצב תנועה: <button id="toggle">השבת סיבוב</button></div>
  </div>
  <canvas id="canvas"></canvas>

  <script type="module">
    import * as THREE from "https://cdn.jsdelivr.net/npm/three@0.167/build/three.module.js";
    import { OrbitControls } from "https://cdn.jsdelivr.net/npm/three@0.167/examples/jsm/controls/OrbitControls.js";

    const canvas = document.getElementById("canvas");
    const renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
    renderer.setSize(window.innerWidth, window.innerHeight);
    renderer.setPixelRatio(window.devicePixelRatio);
    renderer.shadowMap.enabled = true;

    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0x0d1117);

    const hemi = new THREE.HemisphereLight(0xffffff, 0x222233, 0.65);
    scene.add(hemi);
    const key = new THREE.DirectionalLight(0xffffff, 0.9);
    key.position.set(4, 6, 8);
    key.castShadow = true;
    scene.add(key);
    scene.add(new THREE.AmbientLight(0x808080, 0.35));

    const camera = new THREE.PerspectiveCamera(45, window.innerWidth / window.innerHeight, 0.1, 100);
    camera.position.set(6, 5, 8);
    camera.lookAt(0, 0, 0);

    const controls = new OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;
    controls.dampingFactor = 0.08;
    controls.minDistance = 4;
    controls.maxDistance = 16;
    controls.target.set(0, 0, 0);

    const ringRadius = 2.1;
    const cHOffset = 1.1;

    const carbonMaterial = new THREE.MeshStandardMaterial({ color: 0x1f6feb, metalness: 0.3, roughness: 0.2 });
    const hydrogenMaterial = new THREE.MeshStandardMaterial({ color: 0xc9d1d9, metalness: 0.1, roughness: 0.5 });
    const singleBondMaterial = new THREE.MeshStandardMaterial({ color: 0x7f8596, metalness: 0.1, roughness: 0.35 });
    const doubleBondMaterial = new THREE.MeshStandardMaterial({ color: 0xf0a315, metalness: 0.25, roughness: 0.25 });

    const carbonGeom = new THREE.SphereGeometry(0.35, 32, 32);
    const hydrogenGeom = new THREE.SphereGeometry(0.22, 24, 24);
    const bondGeom = new THREE.CylinderGeometry(0.08, 0.08, 1, 24);
    const doubleBondGeom = new THREE.CylinderGeometry(0.06, 0.06, 1, 24);

    const carbons = [];
    const hydrogens = [];

    for (let i = 0; i < 6; i++) {
      const angle = (i / 6) * Math.PI * 2;
      const x = Math.cos(angle) * ringRadius;
      const y = Math.sin(angle) * ringRadius;

      const carbon = new THREE.Mesh(carbonGeom, carbonMaterial);
      carbon.position.set(x, y, 0);
      carbon.castShadow = true;
      carbons.push(carbon);
      scene.add(carbon);

      const hx = Math.cos(angle) * (ringRadius + cHOffset);
      const hy = Math.sin(angle) * (ringRadius + cHOffset);
      const hydrogen = new THREE.Mesh(hydrogenGeom, hydrogenMaterial);
      hydrogen.position.set(hx, hy, 0);
      hydrogen.castShadow = true;
      hydrogens.push(hydrogen);
      scene.add(hydrogen);

      addBond(carbon.position, hydrogen.position, bondGeom, singleBondMaterial);
    }

    for (let i = 0; i < 6; i++) {
      const a = carbons[i].position;
      const b = carbons[(i + 1) % 6].position;
      const isDouble = i % 2 === 0;
      addBond(a, b, isDouble ? doubleBondGeom : bondGeom, isDouble ? doubleBondMaterial : singleBondMaterial, isDouble);
    }

    function addBond(start, end, geometry, material, isDouble = false) {
      const bond = new THREE.Mesh(geometry, material);
      const mid = new THREE.Vector3().addVectors(start, end).multiplyScalar(0.5);
      bond.position.copy(mid);
      const axis = new THREE.Vector3(0, 1, 0);
      const dir = new THREE.Vector3().subVectors(end, start);
      const quat = new THREE.Quaternion().setFromUnitVectors(axis.normalize(), dir.clone().normalize());
      bond.setRotationFromQuaternion(quat);
      bond.scale.set(1, dir.length(), 1);
      bond.castShadow = true;
      bond.receiveShadow = true;
      scene.add(bond);

      if (isDouble) {
        const offset = new THREE.Vector3().crossVectors(dir, new THREE.Vector3(0, 0, 1)).setLength(0.12);
        const bond2 = bond.clone();
        bond.position.add(offset);
        bond2.position.sub(offset);
        scene.add(bond2);
      }
    }

    const grid = new THREE.GridHelper(40, 40, 0x30363d, 0x161b22);
    grid.position.z = -2;
    scene.add(grid);

    let spinning = true;
    const toggleBtn = document.getElementById("toggle");
    toggleBtn.addEventListener("click", () => {
      spinning = !spinning;
      toggleBtn.textContent = spinning ? "השבת סיבוב" : "הפעל סיבוב";
    });

    function animate() {
      requestAnimationFrame(animate);
      if (spinning) {
        scene.rotation.z += 0.0025;
        scene.rotation.y += 0.0015;
      }
      controls.update();
      renderer.render(scene, camera);
    }
    animate();

    window.addEventListener("resize", () => {
      renderer.setSize(window.innerWidth, window.innerHeight);
      camera.aspect = window.innerWidth / window.innerHeight;
      camera.updateProjectionMatrix();
    });
  </script>
</body>
</html>
"""


def main():
    tmp = Path(tempfile.gettempdir()) / "benzene_threejs.html"
    tmp.write_text(HTML, encoding="utf-8")
    webbrowser.open(tmp.as_uri())


if __name__ == "__main__":
    main()

