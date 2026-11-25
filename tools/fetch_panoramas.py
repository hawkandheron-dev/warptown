#!/usr/bin/env python3
"""Fetch the free 360° panoramas Dreamscapes offers, resize them, and write their catalogue.

Usage: python3 tools/fetch_panoramas.py            (downloads into tools/.cache/panos, writes assets/dreamscapes/pano_*.jpg
                                                    and assets/dreamscapes/panos.json; skips files already done)

Sources (both free to reuse):
- Poly Haven HDRIs, CC0: the tonemapped 8K JPG of each.
- ESO full-sphere (2:1) panoramas, CC BY 4.0 with the credit on each image page.

For each panorama it measures, from the image itself: where the sun (or the brightest light) is, the colour of the sky's
light, and the colour along the horizon. Dreamscapes lights its porch furniture and the rotunda with these. It also picks
which way the arch faces: away from a high sun (so the lit landscape is ahead), toward a low one (sunrise, sunset).
"""
import io, json, math, os, re, subprocess, sys
import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, 'tools', '.cache', 'panos'); OUT = os.path.join(ROOT, 'assets', 'dreamscapes')

POLYHAVEN = ['alps_field', 'bell_park_pier', 'bergen', 'blouberg_sunrise_2', 'blue_grotto', 'cannon', 'cape_hill', 'cayley_lookout',
  'champagne_castle_1', 'cliffside', 'crystal_falls', 'dikhololo_night', 'drakensberg_solitary_mountain', 'felsenlabyrinth', 'fish_hoek_beach',
  'flamingo_pan', 'forest_cave', 'fouriesburg_mountain_cloudy', 'fouriesburg_mountain_lookout', 'frozen_lake', 'goegap', 'golden_gate_hills',
  'harties_cliff_view', 'herkulessaulen', 'horn-koppe_snow', 'immenstadter_horn', 'kiara_1_dawn', 'kiara_8_sunset', 'klippad_dawn_1',
  'kloofendal_48d_partly_cloudy', 'kloofendal_misty_morning', 'lago_disola', 'lakeside', 'lakeside_night', 'lakeside_sunrise', 'lauter_waterfall',
  'misty_pines', 'montorfano', 'mossy_forest', 'passendorf_snow', 'pink_sunrise', 'pisztyk', 'pizzo_pernice', 'qwantani_dusk_2', 'qwantani_moonrise',
  'qwantani_night', 'rainforest_trail', 'rocky_ridge', 'rogland_clear_night', 'rogland_moonlit_night', 'rogland_sunset', 'rustig_koppie',
  'satara_night_no_lamps', 'secluded_beach', 'shudu_lake', 'simons_town_rocks', 'small_harbour_sunset', 'snowy_forest_path_01',
  'spiaggia_di_mondello', 'sterkspruit_falls', 'stierberg_sunrise', 'sundowner_overlook', 'sunset_in_the_chalk_quarry', 'table_mountain_1',
  'toposcope_sunset', 'umhlanga_sunrise', 'valley_of_desolation', 'white_cliff_top', 'winter_lake_01']
ESO = ['2016_04_09_ALMA_Dusk_FD360_Pano_Horalek-CC-ext', '2016_04_06_VISTA_night_Pano-VTversion_CC', '2016_04_09_ALMA_Central_Array_Reproj-CC',
  'uhd-vlt-circular-cc-eq-extended', 'uhd-9428-panorama-eq-extended', '2017_11_16_La_Silla_FD_12mm_MW-eq-CC', '150119submilimetre-eq-extended',
  'eso0932a']
# The same place photographed at several hours (Poly Haven): Dreamscapes cross-fades between them by time of day.
SERIES = {
  'kiara': ('Kiara, through the day', ['kiara_1_dawn', 'kiara_2_sunrise', 'kiara_3_morning', 'kiara_4_mid-morning', 'kiara_5_noon', 'kiara_6_afternoon',
            'kiara_7_late-afternoon', 'kiara_8_sunset', 'kiara_9_dusk']),
  'qwantani': ('Qwantani, through the day and night', ['qwantani_dawn', 'qwantani_sunrise', 'qwantani_morning', 'qwantani_mid_morning', 'qwantani_noon',
               'qwantani_afternoon', 'qwantani_late_afternoon', 'qwantani_sunset', 'qwantani_dusk_1', 'qwantani_dusk_2', 'qwantani_night',
               'qwantani_moonrise', 'qwantani_moon_noon']),
  'rogland': ('Rogland, through the day and night', ['rogland_overcast', 'rogland_sunset', 'rogland_clear_night', 'rogland_moonlit_night']),
  'aarfontein': ('Aarfontein, dusk to sunrise', ['aarfontein_dusk', 'aarfontein_dawn', 'aarfontein_dawn_2', 'aarfontein_sunrise']),
  'lakeside': ('Lakeside, through the day and night', ['lakeside_dawn', 'lakeside_sunrise', 'lakeside', 'lakeside_night']),
}
# Hand-chosen facings (0..1 across the image) where the automatic rule isn't the best view
FACING = {'rogland_clear_night': 0.42, 'table_mountain_1': 0.68, 'misty_pines': 0.5, 'lago_disola': 0.70, 'cape_hill': 0.42, 'mossy_forest': 0.62,
  'horn-koppe_snow': 0.32, 'blouberg_sunrise_2': 0.46, 'dikhololo_night': 0.53}


def curl(url, dest):
    if not os.path.exists(dest):
        subprocess.run(['curl', '-sL', '--fail', '-m', '900', '-A', 'Mozilla/5.0', '-o', dest + '.part', url], check=True); os.replace(dest + '.part', dest)
    return dest


def analyse(im):
    """Sun direction (u across 0..1, elevation degrees), its strength, sky light and horizon colour, from a small copy."""
    a = np.asarray(im.resize((512, 256), Image.BILINEAR)).astype(np.float32) / 255
    lum = a @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    up = lum[:128]; j, i = np.unravel_index(np.argmax(up), up.shape)
    sun_u, sun_el, peak = (i + 0.5) / 512, 90 - (j + 0.5) / 256 * 180, float(up[j, i])
    sky = a[8:120].reshape(-1, 3).mean(0); hor = a[118:138].reshape(-1, 3).mean(0); mean = float(lum.mean())
    return sun_u, sun_el, peak, sky, hor, mean


def edges(im):
    """Where the landscape has detail, in the band around and below the horizon: for lining up photos taken at other hours."""
    g = np.asarray(im.convert('L').resize((1024, 512), Image.BILINEAR)).astype(np.float32)[240:400]
    e = np.abs(np.diff(g, axis=1, append=g[:, :1])) + np.abs(np.diff(g, axis=0, append=g[-1:]))
    e = e / (e.mean(1, keepdims=True) + 1e-3); return e - e.mean(1, keepdims=True)


def best_shift(ref, e):
    """How far (as a fraction of the width) photo e is turned relative to ref, by cross-correlating each row around the circle."""
    score = np.real(np.fft.ifft(np.fft.fft(ref, axis=1) * np.conj(np.fft.fft(e, axis=1)), axis=1)).sum(0)
    k = int(np.argmax(score)); peak = score[k] / (np.median(np.abs(score)) + 1e-6)
    return (k / ref.shape[1]) % 1, float(peak)


def main():
    os.makedirs(CACHE, exist_ok=True); os.makedirs(OUT, exist_ok=True)
    ph = json.loads(subprocess.run(['curl', '-sL', 'https://api.polyhaven.com/assets?t=hdris'], capture_output=True, text=True).stdout)
    old = {p['id']: p for p in json.load(open(os.path.join(OUT, 'panos.json')))} if os.path.exists(os.path.join(OUT, 'panos.json')) else {}
    cat = []
    for key in POLYHAVEN + ESO:
        try:
            if key in ESO:
                src = curl(f'https://cdn.eso.org/images/large/{key}.jpg', os.path.join(CACHE, key + '.jpg'))
                page = subprocess.run(['curl', '-sL', '-A', 'Mozilla/5.0', f'https://www.eso.org/public/images/{key}/'], capture_output=True, text=True).stdout
                title = re.sub(r'\s+', ' ', re.search(r'<h1[^>]*>(.*?)</h1>', page, re.S).group(1)).strip()
                cred = re.search(r'Credit:</div>\s*<div[^>]*>(.*?)</div>', page, re.S) or re.search(r'Credit:\s*</[^>]+>\s*<[^>]+>(.*?)</', page, re.S)
                credit = re.sub(r'<[^>]+>', '', cred.group(1)).strip() if cred else 'ESO'
                if not credit.startswith('ESO'): credit = 'ESO/' + credit
                meta = {'source': 'ESO', 'licence': 'CC BY 4.0', 'credit': credit, 'name': title, 'id': 'eso_' + re.sub(r'[^a-z0-9]+', '_', key.lower()).strip('_')}
            else:
                src = curl(f'https://dl.polyhaven.org/file/ph-assets/HDRIs/extra/Tonemapped%20JPG/{key}.jpg', os.path.join(CACHE, key + '.jpg'))
                v = ph.get(key, {})
                meta = {'source': 'Poly Haven', 'licence': 'CC0', 'credit': ', '.join(v.get('authors', {}).keys()) or 'Poly Haven', 'name': v.get('name', key), 'id': 'ph_' + key.replace('-', '_')}
            im = Image.open(src).convert('RGB')
            if abs(im.width / im.height - 2) > 0.05: print('not a full sphere, skipped:', key, im.size, file=sys.stderr); continue
            out = os.path.join(OUT, f'pano_{key}.jpg')
            if not os.path.exists(out): im.resize((4096, 2048), Image.LANCZOS).save(out, quality=80, optimize=True)
            su, se, peak, sky, hor, mean = analyse(im)
            sunlit = bool(peak > 0.97 and se > -2)                          # a clipped highlight above the horizon: the sun (or a bright moon)
            facing = FACING.get(key, ((su + 0.5) % 1 if se > 14 else su) if sunlit else 0.5)
            meta.update({'file': f'pano_{key}.jpg', 'facing': round(facing, 3), 'sunU': round(su, 3), 'sunEl': round(se, 1), 'sunlit': sunlit,
                         'sky': [round(float(c), 3) for c in sky], 'horizon': [round(float(c), 3) for c in hor], 'mean': round(mean, 3)})
            cat.append({**old.get(meta['id'], {}), **meta}); print('ok', key, meta['name'], f"sun {su:.2f}/{se:.0f}° peak {peak:.2f}", file=sys.stderr)
        except Exception as e:
            print('failed', key, e, file=sys.stderr)
    for sid, (title, keys) in SERIES.items():
        frames, ref = [], None
        for key in keys:
            try:
                src = curl(f'https://dl.polyhaven.org/file/ph-assets/HDRIs/extra/Tonemapped%20JPG/{key}.jpg', os.path.join(CACHE, key + '.jpg'))
                im = Image.open(src).convert('RGB'); v = ph.get(key, {}); lon = (v.get('coords') or [0, 0])[1]
                out = os.path.join(OUT, f'pano_{key}.jpg')
                if not os.path.exists(out): im.resize((4096, 2048), Image.LANCZOS).save(out, quality=80, optimize=True)
                t = v.get('date_taken') or 0; hour = ((t % 86400) / 3600 + lon / 15) % 24   # local solar time from UTC and longitude
                e = edges(im)
                if ref is None: ref, shift, peak = e, 0.0, 0.0
                else: shift, peak = best_shift(ref, e)
                if peak < 4: shift = 0.0                                           # too little in common (night): trust the photographer
                su, se, pk, sky, hor, mean = analyse(im)
                frames.append({'key': key, 'file': f'pano_{key}.jpg', 'hour': round(hour, 2), 'shift': round(shift, 4), 'align': round(peak, 1),
                               'sunU': round(su, 3), 'sunEl': round(se, 1), 'sunlit': bool(pk > 0.97 and se > -2), 'sky': [round(float(c), 3) for c in sky],
                               'horizon': [round(float(c), 3) for c in hor], 'mean': round(mean, 3), 'authors': ', '.join(v.get('authors', {}).keys())})
                print('series', sid, key, f'{hour:5.2f}h shift {shift:.3f} (peak {peak:.1f})', file=sys.stderr)
            except Exception as ex:
                print('failed', key, ex, file=sys.stderr)
        if len(frames) < 2: continue
        noon = max(frames, key=lambda f: f['sunEl'] if f['sunlit'] and f['mean'] > 0.2 else -90)   # some sets are stamped in local time, some in UTC (a bright moon isn't the sun):
        if noon['sunlit'] and noon['sunEl'] > 30:                              # anchor the highest sun at about 12:30
            off = 12.5 - noon['hour']
            for f in frames: f['hour'] = round((f['hour'] + off) % 24, 2)
        frames.sort(key=lambda f: f['hour'])
        day = max(frames, key=lambda f: f['mean'])                                   # face away from the brightest frame's sun
        facing = (day['sunU'] - day['shift'] + 0.5) % 1 if day['sunlit'] and day['sunEl'] > 14 else 0.5
        oid = 'series_' + sid
        cat.append({**old.get(oid, {}), 'id': oid, 'name': title, 'source': 'Poly Haven', 'licence': 'CC0', 'credit': ', '.join(sorted({f['authors'] for f in frames if f['authors']})) or 'Poly Haven',
                    'series': frames, 'file': frames[0]['file'], 'facing': round(facing, 3), **{k: day[k] for k in ('sunU', 'sunEl', 'sunlit', 'sky', 'horizon', 'mean')}})
    json.dump(cat, open(os.path.join(OUT, 'panos.json'), 'w'), indent=1)
    print(f'{len(cat)} panoramas', file=sys.stderr)


if __name__ == '__main__':
    main()
