#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
01_pe_analysis.py - Analise estrutural estatica (nao-invasiva) de Snooper.dll
Nao desempacota, nao contorna protecao. Apenas le e documenta o que o arquivo expoe.
Uso: python -I 01_pe_analysis.py <caminho_dll> <pasta_saida>
"""
import sys, os, json, hashlib, datetime
import pefile

def h(path, algo):
    f = getattr(hashlib, algo)()
    with open(path, 'rb') as fh:
        for b in iter(lambda: fh.read(1 << 20), b''):
            f.update(b)
    return f.hexdigest()

def main():
    dll = sys.argv[1]
    out = sys.argv[2]
    data = os.path.join(out, 'data')
    os.makedirs(data, exist_ok=True)

    info = {}
    info['file'] = os.path.basename(dll)
    info['size'] = os.path.getsize(dll)
    info['md5'] = h(dll, 'md5')
    info['sha1'] = h(dll, 'sha1')
    info['sha256'] = h(dll, 'sha256')

    pe = pefile.PE(dll)
    fh, oh = pe.FILE_HEADER, pe.OPTIONAL_HEADER
    info['machine'] = hex(fh.Machine)
    info['arch'] = 'x86 (i386)' if fh.Machine == 0x14c else ('x64' if fh.Machine == 0x8664 else hex(fh.Machine))
    info['timedatestamp_raw'] = fh.TimeDateStamp
    info['timedatestamp_utc'] = datetime.datetime.fromtimestamp(fh.TimeDateStamp, datetime.timezone.utc).isoformat()
    info['characteristics'] = hex(fh.Characteristics)
    info['is_dll'] = bool(fh.Characteristics & 0x2000)
    info['linker'] = f"{oh.MajorLinkerVersion}.{oh.MinorLinkerVersion}"
    info['entry_point_rva'] = hex(oh.AddressOfEntryPoint)
    info['image_base'] = hex(oh.ImageBase)
    info['size_of_image'] = hex(oh.SizeOfImage)
    info['subsystem'] = oh.Subsystem
    info['dll_characteristics'] = hex(oh.DllCharacteristics)
    info['is_dotnet'] = oh.DATA_DIRECTORY[14].VirtualAddress != 0
    info['has_tls'] = hasattr(pe, 'DIRECTORY_ENTRY_TLS')
    if info['has_tls']:
        t = pe.DIRECTORY_ENTRY_TLS.struct
        info['tls_callbacks_va'] = hex(t.AddressOfCallBacks)
    try:
        info['overlay_offset'] = pe.get_overlay_data_start_offset()
        info['overlay_size'] = info['size'] - (info['overlay_offset'] or info['size'])
    except Exception:
        info['overlay_offset'] = None

    # Secoes
    ep = oh.AddressOfEntryPoint
    secs = []
    for i, s in enumerate(pe.sections):
        name = s.Name.rstrip(b'\x00').decode('latin1') or '(sem nome)'
        vsz = s.Misc_VirtualSize
        ep_here = s.VirtualAddress <= ep < s.VirtualAddress + max(vsz, s.SizeOfRawData)
        secs.append({
            'index': i, 'name': name,
            'virtual_address': hex(s.VirtualAddress),
            'virtual_size': hex(vsz),
            'raw_size': hex(s.SizeOfRawData),
            'entropy': round(s.get_entropy(), 3),
            'characteristics': hex(s.Characteristics),
            'exec': bool(s.Characteristics & 0x20000000),
            'write': bool(s.Characteristics & 0x80000000),
            'contains_entry_point': ep_here,
        })
    info['sections'] = secs

    # Imports
    imports = []
    if hasattr(pe, 'DIRECTORY_ENTRY_IMPORT'):
        for e in pe.DIRECTORY_ENTRY_IMPORT:
            fns = [(imp.name.decode('latin1') if imp.name else f'ordinal_{imp.ordinal}') for imp in e.imports]
            imports.append({'dll': e.dll.decode('latin1'), 'count': len(fns), 'functions': fns})
    info['imports'] = imports
    info['import_total'] = sum(x['count'] for x in imports)

    # Exports
    exports = []
    if hasattr(pe, 'DIRECTORY_ENTRY_EXPORT'):
        for x in pe.DIRECTORY_ENTRY_EXPORT.symbols:
            exports.append({'ordinal': x.ordinal,
                            'name': x.name.decode('latin1') if x.name else None,
                            'rva': hex(x.address)})
    info['exports'] = exports

    # Recursos + version info
    res = []
    pe.parse_data_directories()
    verinfo = {}
    for fi in getattr(pe, 'FileInfo', []) or []:
        for e in fi:
            if hasattr(e, 'StringTable'):
                for st in e.StringTable:
                    for k, v in st.entries.items():
                        verinfo[k.decode('latin1')] = v.decode('latin1')
    info['version_info'] = verinfo
    if hasattr(pe, 'DIRECTORY_ENTRY_RESOURCE'):
        for rt in pe.DIRECTORY_ENTRY_RESOURCE.entries:
            tname = rt.name.string.decode('latin1') if rt.name else pefile.RESOURCE_TYPE.get(rt.struct.Id, str(rt.struct.Id))
            res.append(str(tname))
    info['resource_types'] = res

    with open(os.path.join(data, 'pe_info.json'), 'w', encoding='utf-8') as fo:
        json.dump(info, fo, indent=2, ensure_ascii=False)
    print('OK pe_info.json  secoes=%d imports=%d exports=%d' % (len(secs), info['import_total'], len(exports)))

if __name__ == '__main__':
    main()
