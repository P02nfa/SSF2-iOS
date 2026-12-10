import hashlib, importlib.util, pathlib, struct, zlib
root=pathlib.Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('patch_game', root/'scripts/patch-game.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
source=(root/'SSF2-iOS/Web/game/SSF2Portable.swf').read_bytes()
result=mod.patch(source)
original=zlib.decompress(source[8:]);body=zlib.decompress(result[8:])
assert source[:8]==result[:8]
rate_offset=mod.frame_rate_offset(original)
assert struct.unpack('<H', body[rate_offset:rate_offset+2])[0] == 60*256
assert struct.unpack('<H', original[rate_offset:rate_offset+2])[0] != 60*256
instruction_offset=original.index(mod.INITIALIZER)+7
changes=[i for i,(a,b) in enumerate(zip(original,body)) if a!=b]
expected_changes=sorted(i for i in (rate_offset,rate_offset+1,instruction_offset) if original[i]!=body[i])
assert changes==expected_changes
assert original[instruction_offset]==0x26 and body[instruction_offset]==0x27
assert len(body)+8==struct.unpack('<I',result[4:8])[0]
assert mod.patch(source)==result
assert hashlib.sha256(source).hexdigest()==mod.SOURCE_SHA256
for invalid in [b'',result,source[:-1]]:
 try: mod.patch(invalid)
 except (ValueError, zlib.error): pass
 else: raise AssertionError('Unverified inputs must be refused')
print('PASS: pinned input, 60 FPS SWF header, one loader instruction change, valid SWF length, deterministic output, invalid input rejected')
