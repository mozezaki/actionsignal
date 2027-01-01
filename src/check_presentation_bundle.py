"""Validate a newly generated evidence bundle; this is not native PowerPoint rendering."""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / '.deps'))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--bundle', type=Path, required=True)
    args = parser.parse_args()
    from pptx import Presentation
    folder = args.bundle
    manifest = json.loads((folder / 'manifest.json').read_text(encoding='utf-8'))
    assert manifest['status'] == 'evidence_draft_not_final_submission'
    assert manifest['private_message_bodies_read'] is False and manifest['final_test_results'] is False
    assert (manifest['main_slides'], manifest['appendix_slides'], manifest['target_seconds']) == (16, 2, 900)
    assert digest(ROOT / 'src/build_final_evidence_draft.py') == manifest['runner_sha256'], 'Builder differs from bundle'
    for name, expected in manifest['source_hashes'].items():
        assert re.fullmatch(r'[a-zA-Z0-9_]+', name), 'Unexpected source name'
        assert digest(ROOT / 'results' / (name + '.json')) == expected, name
    expected_names = {'ActionSignal_Final_Evidence_Draft.pdf', 'ActionSignal_Final_Evidence_Draft.pptx',
                      'ActionSignal_Hebrew_Speaking_Notes_Draft.html'}
    assert set(manifest['artifacts']) == expected_names
    for name, expected in manifest['artifacts'].items():
        assert digest(folder / name) == expected, name
    deck = Presentation(folder / 'ActionSignal_Final_Evidence_Draft.pptx')
    assert len(deck.slides) == manifest['slides'] == 18
    outside = []
    for index, slide in enumerate(deck.slides, 1):
        assert re.search(r'[\u0590-\u05ff]', slide.notes_slide.notes_text_frame.text), f'Missing Hebrew notes: {index}'
        for shape in slide.shapes:
            if (shape.left < 0 or shape.top < 0 or shape.left + shape.width > deck.slide_width + 10000
                    or shape.top + shape.height > deck.slide_height + 10000):
                outside.append((index, shape.name))
    assert not outside, outside
    pdf = (folder / 'ActionSignal_Final_Evidence_Draft.pdf').read_bytes()
    assert pdf.startswith(b'%PDF-') and len(re.findall(rb'/Type\s*/Page\b', pdf)) == 18
    notes = (folder / 'ActionSignal_Hebrew_Speaking_Notes_Draft.html').read_text(encoding='utf-8')
    assert notes.count('<section>') == 18 and 'dir="rtl"' in notes
    assert len(re.findall(r'[\u0590-\u05ff]', notes)) > 100
    print('Verified 18-slide/page bundle, 900-second plan, Hebrew notes, bounds, source and artifact hashes. Native PowerPoint rendering remains untested.')


if __name__ == '__main__':
    main()
