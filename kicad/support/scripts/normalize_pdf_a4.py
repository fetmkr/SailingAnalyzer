#!/usr/bin/env python3
"""Fit every PDF page to landscape A4, preserving vector content and links."""
from pathlib import Path
import argparse,hashlib,json
from pypdf import PdfReader,PdfWriter
from pypdf.generic import RectangleObject

A4=(297/25.4*72,210/25.4*72)

def normalize_a4(path,report_path=None):
    path=Path(path)
    original_sha=hashlib.sha256(path.read_bytes()).hexdigest()
    reader=PdfReader(path);writer=PdfWriter();writer.clone_document_from_reader(reader)
    sizes=[];texts=[p.extract_text() for p in reader.pages]
    annotations=[len(p['/Annots']) if '/Annots' in p else 0 for p in reader.pages]
    for index,page in enumerate(writer.pages,1):
        assert page.rotation==0 and tuple(page.mediabox.lower_left)==(0,0),'Expected unrotated KiCad page at origin'
        width,height=float(page.mediabox.width),float(page.mediabox.height)
        factor=min(A4[0]/width,A4[1]/height)
        page.scale(factor,factor)
        for box in ['mediabox','cropbox','trimbox','bleedbox','artbox']:
            setattr(page,box,RectangleObject((0,0,*A4)))
        sizes.append({'page':index,'source_points':[width,height],'scale':factor,'output_mm':[297,210]})
    temporary=path.with_name(path.stem+'.a4-tmp.pdf')
    with temporary.open('wb') as stream:writer.write(stream)
    check=PdfReader(temporary)
    assert len(check.pages)==len(reader.pages)
    for i,page in enumerate(check.pages):
        assert abs(float(page.mediabox.width)-A4[0])<.001 and abs(float(page.mediabox.height)-A4[1])<.001
        # Text extraction infers spaces/newlines from the scaled geometry.
        assert ''.join(page.extract_text().split())==''.join(texts[i].split()),'PDF text characters changed'
        assert (len(page['/Annots']) if '/Annots' in page else 0)==annotations[i],'PDF links/annotations lost'
        if annotations[i]:
            before=reader.pages[i]['/Annots'][0].get_object()['/Rect'];after=page['/Annots'][0].get_object()['/Rect']
            assert all(abs(float(a)-float(b)*sizes[i]['scale'])<.001 for a,b in zip(after,before)),'Annotation coordinates not scaled'
    assert len(check.outline)==len(reader.outline),'PDF outline lost'
    temporary.replace(path)
    result={'status':'PASS','page_count':len(sizes),'page_size_mm':[297,210],
        'aspect_ratio_preserved':True,'text_preserved':True,'link_annotation_counts':annotations,
        'vector_content_preserved':True,'input_sha256':original_sha,
        'output_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'pages':sizes}
    if report_path:Path(report_path).write_text(json.dumps(result,indent=2)+'\n')
    return result

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('pdf',type=Path);ap.add_argument('--report',type=Path)
    args=ap.parse_args();result=normalize_a4(args.pdf,args.report)
    print(f"PASS: {result['page_count']} pages, landscape A4 297 x 210 mm; vector content, text and annotations preserved")
