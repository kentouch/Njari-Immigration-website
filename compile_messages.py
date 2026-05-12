"""
import os
import struct
import array

def generate_mo_file(po_content):
    
    import re
    
    # Parse .po file
    translations = {}
    entries = po_content.split('\n\n')
    
    for entry in entries:
        if not entry.strip() or entry.startswith('#'):
            continue
        
        msgid_match = re.search(r'msgid\s+"(.+)"', entry)
        msgstr_match = re.search(r'msgstr\s+"(.+)"', entry)
        
        if msgid_match and msgstr_match:
            msgid = msgid_match.group(1)
            msgstr = msgstr_match.group(1)
            if msgid:  # Skip empty msgid
                translations[msgid] = msgstr
    
    return translations

# Read .po file
po_file = r"c:\Users\ruzin\Desktop\Projects\Personal projects\Web App\Njari Immigration\ConsultancyProject\locale\fr\LC_MESSAGES\django.po"
with open(po_file, 'r', encoding='utf-8') as f:
    po_content = f.read()

translations = generate_mo_file(po_content)

# Import gettext.GNUTranslations workaround
import io
from pathlib import Path

# Create a simple binary MO format
def create_mo(translations):
   
    # MO file format: header + key-offset index + value-offset index + strings
    
    # Sort translations by key
    items = sorted(translations.items())
    
    keys = [item[0].encode('utf-8') for item in items]
    values = [item[1].encode('utf-8') for item in items]
    
    # Calculate offsets
    keyoffset = 7 * 4 + 16 * len(items)
    valueoffset = keyoffset + sum(len(k) + 1 for k in keys)
    
    koffsets = []
    voffsets = []
    
    offset = keyoffset
    for k in keys:
        koffsets.append((len(k), offset))
        offset += len(k) + 1
    
    offset = valueoffset
    for v in values:
        voffsets.append((len(v), offset))
        offset += len(v) + 1
    
    # Create header
    output = io.BytesIO()
    output.write(struct.pack('Iiiiiii',
                            0xde120495,           # Magic number
                            0,                    # Version
                            len(items),           # Number of entries
                            7 * 4,                # Offset of table with original strings
                            7 * 4 + len(items) * 8,  # Offset of table with translated strings
                            0, 0))                # Hash table size (unused)
    
    # Write key/value offset table
    for length, offset in koffsets:
        output.write(struct.pack('ii', length, offset))
    for length, offset in voffsets:
        output.write(struct.pack('ii', length, offset))
    
    # Write strings
    for k in keys:
        output.write(k + b'\x00')
    for v in values:
        output.write(v + b'\x00')
    
    return output.getvalue()

mo_data = create_mo(translations)

# Write MO file
mo_file = r"c:\Users\ruzin\Desktop\Projects\Personal projects\Web App\Njari Immigration\ConsultancyProject\locale\fr\LC_MESSAGES\django.mo"
with open(mo_file, 'wb') as f:
    f.write(mo_data)

print(f"Created {mo_file} with {len(translations)} translations")
"""