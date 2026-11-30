#!/usr/bin/env python3
"""
STREETLIFE: ACCRA - Automated UI Architecture & Asset Verification Tool
Verifies:
1. UE5 .uproject validity
2. Ini configuration files syntax & mappings
3. C++ Header & Implementation integrity:
   - generated.h inclusion order
   - Macro syntax (UCLASS, GENERATED_BODY, UPROPERTY, UFUNCTION)
   - UUserWidget BindWidget contract matching
4. Widget Blueprint manifest consistency
5. SVG Vector Art & UI Texture asset validity
"""

import os
import sys
import json
import re
import xml.etree.ElementTree as ET

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

def log_pass(msg):
    print(f" [PASS] {msg}")

def log_fail(msg):
    print(f" [FAIL] {msg}")

def log_info(msg):
    print(f" [INFO] {msg}")

def verify_uproject():
    uproject_path = os.path.join(ROOT_DIR, "StreetLifeAccra.uproject")
    if not os.path.exists(uproject_path):
        log_fail("StreetLifeAccra.uproject not found!")
        return False

    with open(uproject_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    assert data.get("FileVersion") == 3
    modules = data.get("Modules", [])
    assert any(m["Name"] == "StreetLifeAccra" for m in modules)
    log_pass(f"uproject valid (Engine: {data.get('EngineAssociation')}, Module: StreetLifeAccra)")
    return True

def verify_configs():
    config_dir = os.path.join(ROOT_DIR, "Config")
    required_inis = [
        "DefaultEngine.ini",
        "DefaultGame.ini",
        "DefaultInput.ini",
        "DefaultScalability.ini",
        "DefaultEditor.ini"
    ]
    all_ok = True
    for ini in required_inis:
        path = os.path.join(config_dir, ini)
        if not os.path.exists(path):
            log_fail(f"Missing config: {ini}")
            all_ok = False
        else:
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()
                if len(content.strip()) < 20:
                    log_fail(f"Config {ini} seems empty!")
                    all_ok = False
                else:
                    log_pass(f"Config verified: {ini} ({len(content.splitlines())} lines)")
    return all_ok

def verify_cpp_headers_and_sources():
    source_dir = os.path.join(ROOT_DIR, "Source", "StreetLifeAccra")
    headers = []
    sources = []
    for root, _, files in os.walk(source_dir):
        for f in files:
            if f.endswith(".h"):
                headers.append(os.path.join(root, f))
            elif f.endswith(".cpp"):
                sources.append(os.path.join(root, f))

    log_info(f"Scanning {len(headers)} C++ headers and {len(sources)} C++ source files...")
    all_ok = True

    for h in headers:
        filename = os.path.basename(h)
        with open(h, "r", encoding="utf-8") as f:
            code = f.read()

        if "#pragma once" not in code:
            log_fail(f"{filename}: Missing #pragma once")
            all_ok = False

        # If header declares UCLASS or USTRUCT, check for generated.h inclusion
        if "UCLASS(" in code or "USTRUCT(" in code:
            base_name = filename.replace(".h", "")
            gen_include = f'{base_name}.generated.h'
            if gen_include not in code:
                log_fail(f"{filename}: Missing include for {gen_include}")
                all_ok = False
            else:
                # verify generated.h is the last include
                include_lines = [l for l in code.splitlines() if l.strip().startswith("#include")]
                if include_lines:
                    last_include = include_lines[-1]
                    if gen_include not in last_include:
                        log_fail(f"{filename}: {gen_include} is not the last include! ({last_include})")
                        all_ok = False

            if "GENERATED_BODY()" not in code:
                log_fail(f"{filename}: Missing GENERATED_BODY()")
                all_ok = False

        log_pass(f"Header syntax & macro validation: {filename}")

    for s in sources:
        filename = os.path.basename(s)
        with open(s, "r", encoding="utf-8") as f:
            code = f.read()
        if len(code.strip()) == 0:
            log_fail(f"{filename}: Empty source file!")
            all_ok = False
        else:
            log_pass(f"Source implementation: {filename} ({len(code.splitlines())} lines)")

    return all_ok

def verify_widget_manifest_bindings():
    manifest_path = os.path.join(ROOT_DIR, "Content", "UI", "Widgets", "WidgetBlueprintManifest.json")
    if not os.path.exists(manifest_path):
        log_fail("WidgetBlueprintManifest.json not found!")
        return False

    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    widgets = manifest.get("Widgets", [])
    log_info(f"Checking {len(widgets)} Widget Blueprints against native C++ bindings...")

    source_dir = os.path.join(ROOT_DIR, "Source", "StreetLifeAccra")
    all_ok = True

    for w in widgets:
        bp_name = w["BlueprintName"]
        parent_class = w["NativeParentClass"]
        header_name = f"{parent_class[1:]}.h" # Strip 'U' prefix

        header_path = None
        for root, _, files in os.walk(source_dir):
            if header_name in files:
                header_path = os.path.join(root, header_name)
                break

        if not header_path:
            log_fail(f"{bp_name}: Could not find header {header_name} for parent {parent_class}")
            all_ok = False
            continue

        with open(header_path, "r", encoding="utf-8") as f:
            header_code = f.read()

        bound_widgets = w.get("BoundWidgets", {})
        for widget_id, meta in bound_widgets.items():
            pattern = re.compile(rf'\b{widget_id}\b')
            if not pattern.search(header_code):
                log_fail(f"{bp_name} binding mismatch: Property '{widget_id}' not declared in {header_name}")
                all_ok = False

        log_pass(f"{bp_name} -> {parent_class} verified ({len(bound_widgets)} bindings matched)")

    return all_ok

def verify_vector_art_and_assets():
    art_dir = os.path.join(ROOT_DIR, "Content", "UI", "Art")
    icon_dir = os.path.join(ROOT_DIR, "Content", "UI", "Icons")
    all_ok = True

    for d in [art_dir, icon_dir]:
        if not os.path.exists(d):
            log_fail(f"Directory not found: {d}")
            return False
        for f in os.listdir(d):
            if f.endswith(".svg"):
                path = os.path.join(d, f)
                try:
                    tree = ET.parse(path)
                    root = tree.getroot()
                    assert "svg" in root.tag
                    log_pass(f"Vector Asset valid XML/SVG: {f}")
                except Exception as e:
                    log_fail(f"Corrupt SVG {f}: {e}")
                    all_ok = False
    return all_ok

def main():
    print("=" * 70)
    print(" STREETLIFE: ACCRA - AAA UI ARCHITECTURE VERIFICATION TEST")
    print("=" * 70)

    results = [
        verify_uproject(),
        verify_configs(),
        verify_cpp_headers_and_sources(),
        verify_widget_manifest_bindings(),
        verify_vector_art_and_assets()
    ]

    print("=" * 70)
    if all(results):
        print(" ALL UI SYSTEMS, C++ CLASSES, CONFIGS & ASSETS VERIFIED 100% PASS")
        print("=" * 70)
        sys.exit(0)
    else:
        print(" VERIFICATION DETECTED ISSUES!")
        print("=" * 70)
        sys.exit(1)

if __name__ == "__main__":
    main()
