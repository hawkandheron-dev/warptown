import json, struct, base64, numpy as np, os
ROOT='/home/claude/mk/Modular SciFi MegaKit[Standard]/glTF/'
CT={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32}; NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
def quat_mat(q):
    x,y,z,w=q; return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def node_mat(n):
    if 'matrix' in n: return np.array(n['matrix']).reshape(4,4).T
    M=np.eye(4); R=quat_mat(n.get('rotation',[0,0,0,1])); S=np.diag(n.get('scale',[1,1,1])); M[:3,:3]=R@S; M[:3,3]=n.get('translation',[0,0,0]); return M
def texkey(uri):
    if not uri: return None
    u=uri.lower()
    if 'decals' in u: return 'decals'
    if 'paddedwall' in u: return 'padded'
    if 'trim_03_cables' in u: return 'cables'
    if 'trim_01' in u: return 'trim1'
    if 'trim_02' in u: return 'trim2'
    if 'trim_03' in u: return 'trim3'
    return None
def load(path):
    g=json.load(open(path)); d=os.path.dirname(path); bufs=[open(os.path.join(d,b['uri']),'rb').read() for b in g['buffers']]
    def acc(i):
        a=g['accessors'][i]; bv=g['bufferViews'][a['bufferView']]; dt=CT[a['componentType']]; n=NC[a['type']]
        off=bv.get('byteOffset',0)+a.get('byteOffset',0); stride=bv.get('byteStride',0); isz=np.dtype(dt).itemsize*n
        raw=bufs[bv['buffer']]
        if stride and stride!=isz: arr=np.array([np.frombuffer(raw,dt,n,off+k*stride) for k in range(a['count'])])
        else: arr=np.frombuffer(raw,dt,a['count']*n,off).reshape(a['count'],n)
        return arr.astype(np.float64) if dt==np.float32 else arr
    parts=[]
    world={}
    def walk(ni,P):
        n=g['nodes'][ni]; M=P@node_mat(n); world[ni]=M
        if 'mesh' in n:
            for pr in g['meshes'][n['mesh']]['primitives']:
                pos=acc(pr['attributes']['POSITION'])[:, :3]; nrm=acc(pr['attributes']['NORMAL'])[:, :3] if 'NORMAL' in pr['attributes'] else np.zeros_like(pos)
                uv=acc(pr['attributes']['TEXCOORD_0']) if 'TEXCOORD_0' in pr['attributes'] else None
                idx=acc(pr['indices']).reshape(-1) if 'indices' in pr else np.arange(len(pos))
                p4=np.c_[pos,np.ones(len(pos))]@M.T; nm=(nrm@np.linalg.inv(M[:3,:3]).T); nm/=np.maximum(np.linalg.norm(nm,axis=1,keepdims=True),1e-9)
                mat=g['materials'][pr['material']] if 'material' in pr else {}; pbr=mat.get('pbrMetallicRoughness',{})
                uri=g['images'][g['textures'][pbr['baseColorTexture']['index']]['source']].get('uri') if 'baseColorTexture' in pbr else None
                parts.append(dict(pos=p4[:,:3].copy(), nrm=nm, uv=uv, idx=idx.astype(np.int64), tex=texkey(uri), mname=mat.get('name',''), color=pbr.get('baseColorFactor',[1,1,1,1])))
        for c in n.get('children',[]): walk(c,M)
    for r in g['scenes'][g.get('scene',0)]['nodes']: walk(r,np.eye(4))
    return parts
def convert(name, path, blob):
    parts=load(ROOT+path)
    for p in parts:  # glTF is right-handed: mirror z into Babylon's left-handed frame, and reverse the winding to match
        p['pos'][:,2]*=-1; p['nrm'][:,2]*=-1; t=p['idx'].reshape(-1,3); p['idx']=t[:,[0,2,1]].reshape(-1)
    allp=np.vstack([p['pos'] for p in parts]); mn=allp.min(0); mx=allp.max(0); c=(mn+mx)/2
    shift=np.array([c[0], mn[1], c[2]]) # centred across, base at y = 0 (as the pieces already in the page)
    for p in parts: p['pos']-=shift
    mn=mn-shift; size=np.maximum(mx-mn-0,1e-6); size=(mx-shift)-mn; size=np.maximum(size,1e-6)
    meta={'min':[round(float(v),4) for v in mn],'size':[round(float(v),4) for v in size],'parts':[]}
    def put(arr):
        nonlocal blob
        while len(blob)%4: blob+=b'\0'
        o=len(blob); blob+=arr.tobytes(); return o
    for p in parts:
        nv=len(p['pos']); q=np.round((p['pos']-mn)/size*65535-32768).clip(-32768,32767).astype(np.int16)
        nn=np.round(p['nrm']*127).clip(-127,127).astype(np.int8)
        nm=p['mname'].lower()
        if p['tex']: cls='tex'; col=np.full((nv,3),255,np.uint8); em=None
        elif 'light' in nm: cls='glow'; col=np.full((nv,3),255,np.uint8); em=[1.6,1.35,1.0]
        elif 'glass' in nm: cls='satin'; col=np.tile(np.array([60,78,92],np.uint8),(nv,1)); em=None
        else: cls='matte'; cf=p['color']; col=np.tile((np.array(cf[:3])**(1/2.2)*255).astype(np.uint8),(nv,1)); em=None
        i32=nv>65535; idx=p['idx'].astype(np.uint32 if i32 else np.uint16)
        e={'cls':cls,'em':em,'nv':nv,'ni':len(idx),'i32':i32,'pos':put(q),'nrm':put(nn),'col':put(col),'idx':put(idx)}
        if p['uv'] is not None: e['uv']=put(p['uv'].astype(np.float32))
        if p['tex']: e['tex']=p['tex']
        meta['parts'].append(e)
    return meta, blob

# ---------------------------------------------------------------------------------------------------------------------------
# Converts Quaternius Modular Sci-Fi MegaKit glTF pieces into the page's embedded model format (window.WT_MODELS):
#   meta[name] = { min, size, parts: [{ cls, em, nv, ni, i32, pos, nrm, col, idx, uv?, tex? }] }
# Positions are int16, quantised into the piece's bounding box; normals int8; colours uint8 sRGB (white for textured parts);
# offsets are byte offsets into the base64 'blob', 4-byte aligned. glTF is right-handed, so z is mirrored and the winding
# reversed for Babylon's left-handed frame; each piece is centred across x and z with its base at y = 0.
# Texture keys: trim1, trim2, trim3, cables, padded, decals (all already embedded in WT_MODELS.tex).
# Usage example (from the repo root, with the kit unzipped somewhere):
#   python3 -c "import sys; sys.path.insert(0,'tools'); import megakit_gltf_to_wt_models as m; m.ROOT='/path/to/glTF/'; ..."
# then load WT_MODELS from index.html, call convert(name, 'Props/Prop_X.gltf', blob) for each new piece, store meta[name],
# re-encode the blob and write the JSON back into the <script> that defines window.WT_MODELS.
