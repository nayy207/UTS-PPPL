import os
import json
import re

INPUT_DIR = "diagrams"
OUTPUT_DIR = "output"

def parse_puml(content):
    # --- 1. Parsing Class Diagram (Logika Anda yang sudah ada) ---
    classes = re.findall(r'class\s+(\w+)\s*\{([^}]*)\}', content, re.IGNORECASE)
    enums = re.findall(r'enum\s+(\w+)\s*\{([^}]*)\}', content, re.IGNORECASE)

    class_data = []
    enum_data = []

    # ... (Logika parsing classes dan enums Anda yang sudah ada) ...
    for cls, body in classes:
        attributes = []
        methods = []
        for line in body.splitlines():
            line = line.strip()
            if not line:
                continue
            if line.startswith('-'): # Atribut
                parts = line[1:].split(':')
                if len(parts) == 2:
                    attributes.append({"name": parts[0].strip(), "type": parts[1].strip()})
            elif line.startswith('+'): # Method
                parts = line[1:].split('(')
                if len(parts) >= 2:
                    name = parts[0].strip()
                    param_part = parts[1].split(')')[0]
                    params = []
                    if param_part.strip():
                        for p in param_part.split(','):
                            p = p.strip()
                            if ':' in p:
                                pname, ptype = p.split(':')
                                params.append({"name": pname.strip(), "type": ptype.strip()})
                    return_type = "void"
                    if ':' in line:
                        return_type = line.split(':')[-1].strip()
                    methods.append({"name": name, "parameters": params, "returnType": return_type})
        class_data.append({"name": cls, "attributes": attributes, "methods": methods})

    for enum_name, body in enums:
        values = [v.strip() for v in body.splitlines() if v.strip()]
        enum_data.append({"name": enum_name, "values": values})


    # --- 2. Parsing Statechart Diagram (LOGIKA BARU UNTUK ANDA) ---
    transitions = []
    states_set = set()

    # Pattern untuk mengurai transisi: StateA --> StateB : Trigger/Action
    # \s*(\S+?)\s*-->\s*(\S+?)\s*(?::\s*(.*))?
    # Kelompok 1: State Sumber, Kelompok 2: State Tujuan, Kelompok 3: Label Transisi (Opsional)
    transition_pattern = re.compile(r'^\s*(\S+?)\s*-->\s*(\S+?)\s*(?::\s*(.*))?$', re.MULTILINE)

    # Mencari semua transisi dalam konten
    matches = transition_pattern.findall(content)

    for source, target, label in matches:
        # Menambahkan State Sumber dan Tujuan ke set untuk mendapatkan daftar state unik
        states_set.add(source.strip())
        states_set.add(target.strip())
        
        # Menguraikan label transisi (Event/Guard/Action)
        event = label.strip() if label else None
        
        transitions.append({
            "source": source.strip(),
            "target": target.strip(),
            "event": event
        })

    # Membuat daftar states dari set, mengecualikan State Awal/Akhir jika ada
    # PlantUML menggunakan [*] untuk state awal/akhir
    initial_state = next((s for s in states_set if s == '[*]'), None)
    
    if initial_state:
        states_set.remove(initial_state) # Hapus [*] dari daftar state inti
        
    states = sorted(list(s for s in states_set if s not in ['[*]']))
    
    # --- 3. Menggabungkan Hasil Akhir ---
    result = {
        "classes": class_data,
        "enums": enum_data,
        "states": states,
        "transitions": transitions,
        "initialState": initial_state
    }
    
    return result

def convert_all():
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)

    for file_name in os.listdir(INPUT_DIR):
        if file_name.endswith(".puml"):
            path = os.path.join(INPUT_DIR, file_name)
            with open(path, 'r', encoding='utf-8') as f:
                content = f.read()

            data = parse_puml(content)
            data["project"] = file_name.replace(".puml", "")

            output_path = os.path.join(OUTPUT_DIR, file_name.replace(".puml", ".json"))
            with open(output_path, 'w', encoding='utf-8') as out:
                json.dump(data, out, indent=2, ensure_ascii=False)

            print(f"✅ {file_name} berhasil dikonversi → {output_path}")

if __name__ == "__main__":
    convert_all()