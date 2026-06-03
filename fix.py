"""
AETHER File Fixer v2 — Smart Find & Replace
Features: Bulk replace, auto-find preview, multi-line support
Run: python fix.py
"""

import os
import sys


def highlight_find(content, search_text, context=80):
    """Show where text is found with context."""
    pos = content.find(search_text)
    if pos == -1:
        return None
    start = max(0, pos - context)
    end = min(len(content), pos + len(search_text) + context)
    before = content[start:pos]
    found = content[pos:pos + len(search_text)]
    after = content[pos + len(search_text):end]
    return f"...{before}>>>{found}<<<{after}..."


def bulk_replace(content, replacements):
    """Apply multiple find-replace pairs at once."""
    count = 0
    for find_text, replace_text in replacements:
        if find_text in content:
            content = content.replace(find_text, replace_text)
            count += 1
            print(f"  [OK] Replaced: '{find_text[:50]}...'")
        else:
            print(f"  [!] Not found: '{find_text[:50]}...'")
    return content, count


def main():
    print()
    print("=" * 55)
    print("     AETHER FILE FIXER v2")
    print("     Smart Find & Replace Tool")
    print("=" * 55)
    print()

    file_path = input("  File path (e.g. ui/main_window.py): ").strip()

    if not os.path.exists(file_path):
        print(f"\n  [X] File not found: {file_path}")
        input("\n  Press Enter to exit.")
        return

    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    original = content  # backup
    print(f"\n  File loaded: {len(content)} chars, {content.count(chr(10))} lines")
    print()

    while True:
        print("  ┌─────────────────────────────────┐")
        print("  │  1. Find & Replace (single)      │")
        print("  │  2. Bulk Replace (multiple pairs) │")
        print("  │  3. Search text                   │")
        print("  │  4. Search with context preview   │")
        print("  │  5. Show lines containing text    │")
        print("  │  6. Insert text after line        │")
        print("  │  7. Delete lines containing text  │")
        print("  │  8. Undo all changes              │")
        print("  │  9. Save & Exit                   │")
        print("  │  0. Exit without saving           │")
        print("  └─────────────────────────────────┘")
        print()

        choice = input("  Choose (0-9): ").strip()

        if choice == "1":
            print("\n  --- FIND & REPLACE ---")
            print("  (Use \\n for newline)")
            find_text = input("  FIND: ").replace("\\n", "\n")

            # Auto-preview before replacing
            if find_text in content:
                count = content.count(find_text)
                print(f"\n  ✓ FOUND {count} time(s)!")
                preview = highlight_find(content, find_text)
                if preview:
                    print(f"  Preview: {preview[:200]}")
                print()
                replace_text = input("  REPLACE WITH: ").replace("\\n", "\n")
                content = content.replace(find_text, replace_text)
                print(f"\n  [OK] Replaced {count} occurrence(s)!")
            else:
                print(f"\n  [!] NOT FOUND: '{find_text[:60]}'")
                # Suggest similar
                words = find_text.split()
                if words:
                    first_word = words[0]
                    if first_word in content:
                        print(f"  [?] But '{first_word}' exists in file. Check spelling?")

        elif choice == "2":
            print("\n  --- BULK REPLACE ---")
            print("  Enter pairs one by one. Type 'done' when finished.")
            print("  (Use \\n for newline)")
            print()
            pairs = []
            pair_num = 1
            while True:
                print(f"  Pair #{pair_num}:")
                find_text = input("    FIND (or 'done'): ").strip()
                if find_text.lower() == 'done':
                    break
                replace_text = input("    REPLACE WITH: ").strip()
                find_text = find_text.replace("\\n", "\n")
                replace_text = replace_text.replace("\\n", "\n")

                # Auto-check if exists
                if find_text in content:
                    print(f"    ✓ Found in file!")
                else:
                    print(f"    ✗ NOT found — will be skipped")

                pairs.append((find_text, replace_text))
                pair_num += 1
                print()

            if pairs:
                print(f"\n  Applying {len(pairs)} replacement(s)...")
                content, count = bulk_replace(content, pairs)
                print(f"\n  [OK] {count}/{len(pairs)} replacements applied!")

        elif choice == "3":
            search = input("\n  Search for: ").strip()
            if search in content:
                count = content.count(search)
                print(f"\n  ✓ FOUND {count} time(s)!")
            else:
                print(f"\n  ✗ Not found!")
                # Suggest partial matches
                if len(search) > 5:
                    partial = search[:len(search)//2]
                    if partial in content:
                        print(f"  [?] Partial match '{partial}' exists. Check full text?")

        elif choice == "4":
            search = input("\n  Search with preview: ").strip()
            if search in content:
                preview = highlight_find(content, search, context=120)
                count = content.count(search)
                print(f"\n  ✓ FOUND {count} time(s)!")
                print(f"\n  Context:\n  {preview[:300]}")
            else:
                print(f"\n  ✗ Not found!")

        elif choice == "5":
            search = input("\n  Show lines containing: ").strip()
            lines = content.split('\n')
            found_lines = []
            for i, line in enumerate(lines, 1):
                if search in line:
                    found_lines.append((i, line.strip()))

            if found_lines:
                print(f"\n  Found in {len(found_lines)} line(s):")
                for num, line in found_lines[:20]:
                    print(f"    Line {num}: {line[:100]}")
                if len(found_lines) > 20:
                    print(f"    ... and {len(found_lines) - 20} more")
            else:
                print(f"\n  ✗ Not found in any line!")

        elif choice == "6":
            print("\n  --- INSERT AFTER LINE ---")
            after = input("  After line containing: ").strip()
            new_line = input("  Insert this line: ").replace("\\n", "\n")

            lines = content.split('\n')
            inserted = False
            for i, line in enumerate(lines):
                if after in line:
                    lines.insert(i + 1, new_line)
                    inserted = True
                    print(f"\n  [OK] Inserted after line {i + 1}!")
                    break

            if inserted:
                content = '\n'.join(lines)
            else:
                print(f"\n  [!] Line not found!")

        elif choice == "7":
            search = input("\n  Delete lines containing: ").strip()
            lines = content.split('\n')
            before_count = len(lines)
            lines = [l for l in lines if search not in l]
            removed = before_count - len(lines)
            if removed:
                content = '\n'.join(lines)
                print(f"\n  [OK] Removed {removed} line(s)!")
            else:
                print(f"\n  [!] No matching lines found!")

        elif choice == "8":
            content = original
            print(f"\n  [OK] All changes undone!")

        elif choice == "9":
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            changed = content != original
            if changed:
                print(f"\n  [OK] File saved with changes: {file_path}")
            else:
                print(f"\n  [OK] File saved (no changes): {file_path}")
            input("\n  Press Enter to exit.")
            return

        elif choice == "0":
            if content != original:
                confirm = input("\n  You have unsaved changes. Exit anyway? (y/n): ").strip().lower()
                if confirm != 'y':
                    continue
            print("\n  Exiting without saving.")
            input("\n  Press Enter to exit.")
            return

        print()


if __name__ == "__main__":
    main()