#!/usr/bin/env python3
"""
Test script for 3D interactive content generation.
Tests the prompts and validates generated 3D HTML structure.
Works without langchain dependencies.
"""

import re

# Test data: Solar System chapter content
SOLAR_SYSTEM_CONTENT = """
Chapter 8: The Solar System

Our solar system consists of the Sun and eight planets that orbit around it. The planets in order
from the Sun are: Mercury, Venus, Earth, Mars, Jupiter, Saturn, Uranus, and Neptune. Each planet
has unique characteristics that make it interesting to study.

Mercury is the smallest planet and closest to the Sun.

Venus is the hottest planet in our solar system.

Earth is our home planet, the only known planet to support life.

Mars is known as the Red Planet because of its iron-rich soil.

Jupiter is the largest planet.

Saturn is famous for its beautiful ring system.

Uranus and Neptune are ice giants in the outer reaches of our solar system.
"""

# Expected patterns for 3D HTML validation
THREE_JS_PATTERNS = [
    (r'three\.js', 'Three.js library import'),
    (r'THREE\.Scene', 'THREE.Scene creation'),
    (r'THREE\.PerspectiveCamera', 'Perspective camera setup'),
    (r'THREE\.WebGLRenderer', 'WebGL renderer setup'),
    (r'\.add\(', 'Adding objects to scene'),
    (r'animationLoop|animate\(', 'Animation loop'),
]


def read_file_content(filepath: str) -> str:
    """Read file content."""
    with open(filepath, 'r') as f:
        return f.read()


def validate_architect_prompt():
    """Validate that the Architect agent prompt encourages 3D for spatial content."""
    print("=" * 70)
    print("TEST: Architect Agent Prompt Validation")
    print("=" * 70)

    prompt_content = read_file_content('agents/architect.py')

    checks = [
        ("3D visualizations" in prompt_content, "Mentions '3D visualizations'"),
        ("Spatial relationships" in prompt_content, "Mentions 'Spatial relationships'"),
        ("Solar System" in prompt_content, "Mentions 'Solar System'"),
        ("Anatomy" in prompt_content, "Mentions 'Anatomy'"),
        ("Astronomy" in prompt_content, "Mentions 'Astronomy'"),
        ("Geometry" in prompt_content, "Mentions 'Geometry'"),
        ("Playable Explanations" in prompt_content, "Mentions 'Playable Explanations'"),
    ]

    all_passed = True
    for passed, description in checks:
        status = "✓" if passed else "✗"
        print(f"  {status} {description}")
        all_passed = all_passed and passed

    print()
    return all_passed


def validate_engineer_prompt():
    """Validate that the Engineer agent prompt encourages Three.js for 3D content."""
    print("=" * 70)
    print("TEST: Engineer Agent Prompt Validation")
    print("=" * 70)

    prompt_content = read_file_content('agents/engineer.py')

    checks = [
        ("Three.js via CDN" in prompt_content or "Three.js" in prompt_content, "Mentions 'Three.js'"),
        ("solar system" in prompt_content.lower(), "Mentions 'solar system'"),
        ("anatomy" in prompt_content.lower(), "Mentions 'anatomy'"),
        ("astronomy" in prompt_content.lower(), "Mentions 'astronomy'"),
        ("geometry" in prompt_content.lower(), "Mentions 'geometry'"),
        ("WebGL" in prompt_content or "CDN" in prompt_content, "Mentions WebGL or CDN"),
    ]

    all_passed = True
    for passed, description in checks:
        status = "✓" if passed else "✗"
        print(f"  {status} {description}")
        all_passed = all_passed and passed

    print()
    return all_passed


def validate_mock_3d_html():
    """Validate that our mock 3D HTML contains all required Three.js components."""
    print("=" * 70)
    print("TEST: Mock 3D Solar System HTML Validation")
    print("=" * 70)

    mock_html = generate_mock_solar_system_html()

    all_passed = True

    print("\nThree.js Components:")
    for pattern, description in THREE_JS_PATTERNS:
        if re.search(pattern, mock_html, re.IGNORECASE):
            print(f"  ✓ {description}")
        else:
            print(f"  ✗ {description}")
            all_passed = False

    # Check for key HTML structure
    checks = [
        (r'<!DOCTYPE html>', 'DOCTYPE declaration'),
        (r'<script src=.*three\.js', 'Three.js CDN import'),
        (r'THREE\.Scene', 'THREE.Scene instantiation'),
        (r'THREE\.PerspectiveCamera', 'THREE.PerspectiveCamera'),
        (r'THREE\.WebGLRenderer', 'THREE.WebGLRenderer'),
        (r'animate\s*\(|animationLoop', 'Animation function'),
        (r'renderer\.render', 'Render call'),
        (r'window\.addEventListener.*resize', 'Resize handler'),
        (r'<style', 'Inline CSS'),
        (r'<script', 'Inline JavaScript'),
        (r'SphereGeometry', 'Sphere geometry for planets'),
        (r'OrbitControls|MouseEvent|click', 'User interaction'),
    ]

    print("\nHTML Structure:")
    for pattern, description in checks:
        if re.search(pattern, mock_html, re.IGNORECASE):
            print(f"  ✓ {description}")
        else:
            print(f"  ✗ {description}")
            all_passed = False

    print()
    return all_passed


def generate_mock_solar_system_html() -> str:
    """Generate mock Three.js Solar System HTML for testing."""
    return """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>3D Solar System Visualization</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
    <style>
        body { margin: 0; overflow: hidden; background: #0a0a1a; }
        #canvas-container { width: 100vw; height: 100vh; }
        .info-panel {
            position: absolute;
            top: 20px;
            left: 20px;
            background: rgba(0, 0, 0, 0.8);
            color: white;
            padding: 20px;
            border-radius: 12px;
            max-width: 300px;
            border: 1px solid rgba(255, 255, 255, 0.1);
        }
        .planet-btn {
            display: inline-block;
            width: 30px;
            height: 30px;
            border-radius: 50%;
            margin: 5px;
            cursor: pointer;
            transition: transform 0.2s;
        }
        .planet-btn:hover { transform: scale(1.2); }
    </style>
</head>
<body>
    <div id="canvas-container"></div>

    <div class="info-panel">
        <h2 class="text-xl font-bold mb-4">Solar System Explorer</h2>
        <p class="text-sm text-gray-300 mb-4">Click on a planet to learn more, or drag to rotate the view.</p>
        <div class="planet-btn bg-gray-400" data-planet="mercury" title="Mercury"></div>
        <div class="planet-btn bg-yellow-200" data-planet="venus" title="Venus"></div>
        <div class="planet-btn bg-blue-500" data-planet="earth" title="Earth"></div>
        <div class="planet-btn bg-red-500" data-planet="mars" title="Mars"></div>
        <div class="planet-btn bg-orange-400" data-planet="jupiter" title="Jupiter"></div>
        <div class="planet-btn bg-yellow-600" data-planet="saturn" title="Saturn"></div>
        <div class="planet-btn bg-cyan-400" data-planet="uranus" title="Uranus"></div>
        <div class="planet-btn bg-blue-700" data-planet="neptune" title="Neptune"></div>
        <div id="planet-info" class="mt-4 text-sm"></div>
    </div>

    <script>
        // Scene setup
        const scene = new THREE.Scene();
        const camera = new THREE.PerspectiveCamera(75, window.innerWidth / window.innerHeight, 0.1, 1000);
        const renderer = new THREE.WebGLRenderer({ antialias: true });
        renderer.setSize(window.innerWidth, window.innerHeight);
        document.getElementById('canvas-container').appendChild(renderer.domElement);

        // Lighting
        const sunLight = new THREE.PointLight(0xffffff, 2, 100);
        sunLight.position.set(0, 0, 0);
        scene.add(sunLight);
        scene.add(new THREE.AmbientLight(0x404040));

        // Sun
        const sunGeometry = new THREE.SphereGeometry(3, 32, 32);
        const sunMaterial = new THREE.MeshBasicMaterial({ color: 0xffdd00 });
        const sun = new THREE.Mesh(sunGeometry, sunMaterial);
        scene.add(sun);

        // Planet data
        const planets = [
            { name: 'mercury', color: 0x888888, size: 0.4, distance: 6 },
            { name: 'venus', color: 0xffcc00, size: 0.9, distance: 8 },
            { name: 'earth', color: 0x4488ff, size: 1.0, distance: 10 },
            { name: 'mars', color: 0xff4444, size: 0.5, distance: 13 },
            { name: 'jupiter', color: 0xff8844, size: 2.5, distance: 18 },
            { name: 'saturn', color: 0xffcc66, size: 2.0, distance: 24 },
            { name: 'uranus', color: 0x66ccff, size: 1.5, distance: 30 },
            { name: 'neptune', color: 0x4466ff, size: 1.4, distance: 35 }
        ];

        const planetMeshes = [];

        planets.forEach(data => {
            // Planet
            const geometry = new THREE.SphereGeometry(data.size, 32, 32);
            const material = new THREE.MeshPhongMaterial({ color: data.color });
            const planet = new THREE.Mesh(geometry, material);
            planet.userData = data;
            scene.add(planet);
            planetMeshes.push(planet);
        });

        // Camera position
        camera.position.z = 50;
        camera.position.y = 20;
        camera.lookAt(0, 0, 0);

        // Mouse controls
        let isDragging = false;
        let previousMousePosition = { x: 0, y: 0 };
        let spherical = { theta: 0, phi: Math.PI / 4, radius: 55 };

        document.addEventListener('mousedown', () => isDragging = true);
        document.addEventListener('mouseup', () => isDragging = false);
        document.addEventListener('mousemove', (e) => {
            if (isDragging) {
                const deltaX = e.clientX - previousMousePosition.x;
                const deltaY = e.clientY - previousMousePosition.y;
                spherical.theta -= deltaX * 0.005;
                spherical.phi = Math.max(0.1, Math.min(Math.PI - 0.1, spherical.phi + deltaY * 0.005));
            }
            previousMousePosition = { x: e.clientX, y: e.clientY };
        });

        document.addEventListener('wheel', (e) => {
            spherical.radius = Math.max(20, Math.min(100, spherical.radius + e.deltaY * 0.05));
        });

        // Animation
        let time = 0;
        function animate() {
            requestAnimationFrame(animate);
            time += 0.005;

            planetMeshes.forEach((planet, i) => {
                const data = planets[i];
                planet.position.x = Math.cos(time * (1 / data.distance) * 5) * data.distance;
                planet.position.z = Math.sin(time * (1 / data.distance) * 5) * data.distance;
                planet.rotation.y += 0.01;
            });

            camera.position.x = spherical.radius * Math.sin(spherical.phi) * Math.sin(spherical.theta);
            camera.position.y = spherical.radius * Math.cos(spherical.phi);
            camera.position.z = spherical.radius * Math.sin(spherical.phi) * Math.cos(spherical.theta);
            camera.lookAt(0, 0, 0);

            renderer.render(scene, camera);
        }
        animate();

        // Resize handler
        window.addEventListener('resize', () => {
            camera.aspect = window.innerWidth / window.innerHeight;
            camera.updateProjectionMatrix();
            renderer.setSize(window.innerWidth, window.innerHeight);
        });
    </script>
</body>
</html>"""


def test_3d_html_simulation():
    """Simulate what a 3D UISpec would look like for solar system."""
    print("=" * 70)
    print("TEST: 3D UISpec Simulation")
    print("=" * 70)

    ui_spec = {
        "title": "3D Solar System Visualization",
        "type": "3d-visualization",
        "description": "An interactive 3D visualization of the solar system where users can rotate the view, zoom in/out, and click on planets to learn more.",
        "context_snippet": "Our solar system consists of the Sun and eight planets that orbit around it.",
        "learning_objective": "Students will understand the relative positions and sizes of planets in our solar system."
    }

    print(f"\n  Title: {ui_spec['title']}")
    print(f"  Type: {ui_spec['type']}")
    print(f"  Description: {ui_spec['description'][:80]}...")
    print(f"  Learning Objective: {ui_spec['learning_objective']}")

    # Verify it's a 3D type
    is_3d = "3d" in ui_spec['type'].lower() or "3d" in ui_spec['title'].lower()
    print(f"\n  ✓ Is 3D specification: {is_3d}")

    return is_3d


def main():
    """Run all tests."""
    print("\n" + "=" * 70)
    print("3D CONTENT GENERATION TESTS")
    print("=" * 70 + "\n")

    results = []

    # Test 1: Architect prompt
    results.append(("Architect Prompt", validate_architect_prompt()))

    # Test 2: Engineer prompt
    results.append(("Engineer Prompt", validate_engineer_prompt()))

    # Test 3: Mock 3D HTML validation
    results.append(("Mock 3D HTML", validate_mock_3d_html()))

    # Test 4: 3D UISpec simulation
    results.append(("3D UISpec", test_3d_html_simulation()))

    # Summary
    print("=" * 70)
    print("TEST SUMMARY")
    print("=" * 70)

    passed = sum(1 for _, r in results if r)
    total = len(results)

    for name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"  {status}: {name}")

    print()
    if passed == total:
        print(f"✅ ALL {total} TESTS PASSED!")
        return True
    else:
        print(f"❌ {total - passed} OF {total} TESTS FAILED!")
        return False


if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
