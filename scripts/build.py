#!/usr/bin/env python3
"""Build the complete, dependency-free GitHub Pages site from editable JSON."""
import html
import hashlib
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'dist'
OUT.mkdir(exist_ok=True)
def read(name):
    return json.loads((ROOT / 'content' / (name + '.json')).read_text())
p, pubs, projects = read('profile'), read('publications'), read('projects')
def e(s):
    return html.escape(str(s), quote=True)
def link(url, label, cls='', new_tab=False):
    if url == 'assets/Denisa-Qosja-CV.pdf':
        url += '?v=' + asset_version(url)
    attributes = ' target="_blank" rel="noopener noreferrer"' if new_tab else ''
    hint = '<span class="sr-only"> (opens in a new tab)</span>' if new_tab else ''
    return f'<a class="{cls}" href="{e(url)}"{attributes}>{e(label)}{hint}</a>'
def asset_version(path):
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()[:12]
def profile_icon(url, label, new_tab=False):
    filenames = {'Email': 'email', 'LinkedIn': 'linkedin', 'GitHub': 'github', 'Google Scholar': 'scholar', 'CV': 'cv'}
    path = 'assets/icons/' + filenames[label] + '.svg'
    hint = (' (PDF, opens in a new tab)' if label == 'CV' else ' (opens in a new tab)') if new_tab else ''
    attributes = ' target="_blank" rel="noopener noreferrer"' if new_tab else ''
    if label == 'CV':
        url += '?v=' + asset_version(url)
    return f'<a class="profile-resource" href="{e(url)}" aria-label="{e(label + hint)}" title="{e(label + hint)}"{attributes}><img src="{path}?v={asset_version(path)}" width="24" height="24" alt="" aria-hidden="true"></a>'
def tags(items):
    return '<ul class="tags">' + ''.join(f'<li>{e(x)}</li>' for x in items) + '</ul>'
def heading(kicker, title, intro=''):
    return f'<header class="page-heading"><p class="eyebrow">{kicker}</p><h1>{title}</h1>' + (f'<p class="lede">{intro}</p>' if intro else '') + '</header>'
def author_list(items):
    return ', '.join(f'<strong>{e(x)}</strong>' if x == p['name'] else e(x) for x in items)
def featured_project_card(featured):
    project = next(x for x in projects if x['id'] == featured['project_id'])
    destination = project.get('project_url') or ('projects.html#' + project['id'])
    image_src = 'assets/' + featured['image']
    image_url = image_src + '?v=' + asset_version(image_src)
    title_id = 'featured-' + project['id']
    return f'''<article class="home-project-card" aria-labelledby="{title_id}">
    <a class="home-project-visual" href="{e(image_url)}" target="_blank" rel="noopener noreferrer" aria-label="Open full-size scientific figure for {e(project['title'])} (opens in a new tab)"><img src="{e(image_url)}" width="{featured['width']}" height="{featured['height']}" alt="{e(featured['alt'])}" loading="lazy" decoding="async"></a>
    <div class="home-project-copy"><p class="home-project-area">{e(featured['area'])}</p><h3 id="{title_id}">{e(project['title'])}</h3><p class="home-project-description">{e(featured['description'])}</p><a class="home-project-link" href="{e(destination)}" target="_blank" rel="noopener noreferrer" aria-label="View project: {e(project['title'])} (opens in a new tab)">View project<span class="sr-only"> (opens in a new tab)</span></a></div></article>'''
def pub_preview(x):
    figure = x.get('publication_figure', x)
    image_src = 'assets/' + figure['image']
    image_url = image_src + '?v=' + asset_version(image_src)
    return f'''<article class="publication-preview" id="{x['id']}">
      <a class="publication-thumbnail" href="publications.html#{x['id']}" aria-label="Publication details: {e(x['title'])}"><img src="{e(image_url)}" alt="{e(figure['alt'])}" width="{figure.get('width',640)}" height="{figure.get('height',400)}" loading="lazy"></a>
      <div class="publication-preview-content"><header class="publication-preview-heading"><h3>{link('publications.html#'+x['id'], x['title'])}</h3><p class="publication-preview-meta">{e(x['venue'])} <span>·</span> {x['year']}</p></header>
      <p class="pub-summary">{e(x['summary'])}</p><div class="publication-preview-links">{link(x['url'], 'Paper', new_tab=True)}{link('https://doi.org/'+x['doi'], 'DOI', new_tab=True)}</div></div></article>'''
def pub_row(x, new_tab=False):
    figure = x.get('publication_figure', x)
    image_src = 'assets/' + figure['image']
    image_url = image_src + '?v=' + asset_version(image_src)
    figure_source = link(figure['figure_source_url'], figure['figure_source_label'], new_tab=True) if figure.get('figure_source_url') else ''
    credit = f' <span class="figure-credit">{e(figure["figure_credit"])}' + (' ' + link(figure['figure_license_url'], 'CC BY 4.0', new_tab=True) if figure.get('figure_license_url') else '') + '</span>' if figure.get('figure_credit') else ''
    caption = f'<figcaption>{e(figure["figure_caption"])} {figure_source}{credit}</figcaption>' if figure.get('figure_caption') else ''
    detail = f'''<details class="abstract"><summary>Abstract <span aria-hidden="true">+</span></summary><p>{e(x['abstract'])}</p><p class="small">Summary of the published abstract and paper. {link(x['url'], 'Read the original publication', new_tab=new_tab)}.</p></details>
    <details class="citation"><summary>BibTeX</summary><pre id="bib-{x['id']}">{e(x['bibtex'])}</pre><button type="button" class="text-button copy-citation" data-copy="bib-{x['id']}">Copy citation</button></details>'''
    pdf = link(x['pdf'], 'PDF', 'resource-link', new_tab=new_tab) if x.get('pdf') else ''
    project = link(x['project_url'], 'Project', 'resource-link', new_tab=new_tab) if x.get('project_url') else ''
    return f'''<article class="publication publication-detailed" id="{x['id']}">
      <figure class="publication-figure"><a class="pub-image" href="{e(image_url)}" target="_blank" rel="noopener noreferrer" aria-label="Open full-size figure for {e(x['title'])} (opens in a new tab)"><img src="{e(image_url)}" alt="{e(figure['alt'])}" width="{figure.get('width',640)}" height="{figure.get('height',400)}" loading="lazy"></a>{caption}</figure>
      <div class="pub-content"><p class="overline">{x['year']} <span>·</span> {e(x['topic'])}</p><h3>{link(x['url'], x['title'], new_tab=new_tab)}</h3>
      <p class="authors">{author_list(x['authors'])}</p><p class="venue">{e(x['venue'])}</p>
      {f'<p class="small">{e(x["note"])}</p>' if x.get('note') else ''}
      <p class="pub-summary">{e(x['summary'])}</p><div class="resource-links">{link(x['url'], 'Paper', 'resource-link', new_tab=new_tab)}{pdf}{link('https://doi.org/'+x['doi'], 'DOI', 'resource-link', new_tab=new_tab)}{link('assets/citations/'+x['id']+'.bib', 'Citation', 'resource-link', new_tab=new_tab)}{project}</div>{detail}</div></article>'''
def timeline(items, education=False):
    return '<div class="timeline">' + ''.join(f'''<article class="timeline-entry"><p class="dates">{e(x['dates'])}</p><div><h3>{e(x['degree'] if education else x['role'])}</h3><p class="institution">{e(x['institution'])}</p><p class="small">{e(x['location'])}</p>{f'<p>{e(x["description"])}</p>' if x['description'] else ''}</div></article>''' for x in items) + '</div>'
def render(file, title, content):
    navigation = [
        ('index.html#about', 'About', 'index.html'),
        ('cv.html', 'Experience', 'cv.html'),
        ('projects.html', 'Projects', 'projects.html'),
        ('publications.html', 'Publications', 'publications.html'),
    ]
    nav = ''.join(f'<a href="{href}"'+(' aria-current="page"' if current == file else '')+f'>{label}</a>' for href,label,current in navigation)
    nav += link('assets/Denisa-Qosja-CV.pdf', 'CV', new_tab=True)
    description = 'Denisa Qosja — machine learning for radar and remote sensing. Research, publications, projects, education, and CV.'
    (OUT/file).write_text(f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="{description}"><meta name="theme-color" content="#163f62"><meta property="og:title" content="{e(title)} | Denisa Qosja"><meta property="og:description" content="{description}"><meta property="og:type" content="website">
<title>{e(title)} | Denisa Qosja</title><link rel="icon" href="assets/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="assets/styles.css?v={asset_version('web/styles.css')}"><script src="assets/main.js?v={asset_version('web/main.js')}" defer></script></head>
<body><a class="skip-link" href="#main">Skip to content</a><header class="site-header"><div class="header-inner"><a class="brand" href="index.html" aria-label="Denisa Qosja home">DQ<span>.</span></a><button class="nav-toggle" type="button" aria-controls="main-navigation" aria-expanded="false"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" aria-hidden="true"><path d="M4 6h16M4 12h16M4 18h16"/></svg><span>Menu</span></button><nav id="main-navigation" class="site-nav" aria-label="Main navigation">{nav}</nav></div></header>
<main id="main" class="container">{content}</main>
<footer class="site-footer container"><span>© 2026 Denisa Qosja</span><div>{link(p['scholar'],'Google Scholar')}{link(p['github'],'GitHub')}{link(p['orcid'],'ORCID')}</div></footer><p class="sr-only" id="announcement" role="status" aria-live="polite"></p></body></html>''')

home = f'''<section id="about" class="profile" aria-labelledby="name"><div class="profile-heading"><p class="eyebrow">About me</p><h1 id="name">{e(p['name'])}</h1><p class="profile-role">{e(p['headline'])}<span aria-hidden="true"> · </span>{link('https://www.fhr.fraunhofer.de/en.html',p['affiliation'],new_tab=True)}</p></div><img class="profile-photo" src="assets/denisa-qosja.jpg" alt="Portrait of Denisa Qosja" width="640" height="720" fetchpriority="high"><div class="profile-bio">{''.join('<p>'+e(paragraph)+'</p>' for paragraph in p['about'])}</div><div id="research" class="profile-keywords" aria-label="Research keywords">{tags(p['interests'])}</div><div class="profile-meta"><nav class="profile-resources" aria-label="Profile links">{profile_icon('mailto:'+p['email'],'Email',new_tab=True)}{profile_icon(p['scholar'],'Google Scholar',new_tab=True)}{profile_icon(p['github'],'GitHub',new_tab=True)}{profile_icon(p['linkedin'],'LinkedIn',new_tab=True)}{profile_icon('assets/Denisa-Qosja-CV.pdf','CV',new_tab=True)}</nav></div></section>
<section id="featured-projects" class="section"><div class="section-title"><div><h2>Projects</h2></div>{link('projects.html','Explore projects','section-link',new_tab=True)}</div><div class="home-project-grid">{''.join(featured_project_card(x) for x in read('featured_projects'))}</div></section>
<section id="publications" class="section" aria-labelledby="publications-title"><div class="section-title"><h2 id="publications-title">Publications</h2>{link('publications.html','Explore publications','section-link',new_tab=True)}</div><div class="publication-previews">{''.join(pub_preview(x) for x in pubs)}</div></section>
<section class="section background-section"><div><h2>Background</h2><p>I joined Fraunhofer FHR in 2022 after completing my master’s at FAU Erlangen-Nürnberg. My earlier work at Fraunhofer IIS explored synthetic visual data, depth estimation, and image coding.</p>{link('cv.html','Education & experience','section-link',new_tab=True)}</div><div id="contact" class="contact-note"><h2>Get in touch</h2><p>For research discussions and collaboration:</p>{link('mailto:'+p['email'],p['email'],new_tab=True)}<p class="small">{link(p['linkedin'],'LinkedIn',new_tab=True)} · {link(p['orcid'],'ORCID',new_tab=True)}</p></div></section>'''
render('index.html',p['headline'],home)

publication_content = '<header class="page-heading"><h1>Publications</h1><p class="lede">Research on learning from radar signals, generating SAR images, and recognising targets.</p></header>'
publication_content += f'''<div class="publication-tools">{link(p['scholar'],'Google Scholar profile','section-link',new_tab=True)}<a href="assets/publications.bib" class="section-link" download>Download bibliography</a></div>
<div id="publication-list">{''.join(pub_row(x) for x in pubs)}</div>'''
render('publications.html', 'Publications', publication_content)

project_content = heading('Selected code & experiments','Projects','A closer look at the methods, data, and code behind my work.')
project_content += '<nav class="project-jumps" aria-label="Projects">'+''.join(link('#'+x['id'],x['title']) for x in projects)+'</nav>'
for x in projects:
    related = ''
    if x.get('related'):
        paper = next(y for y in pubs if y['id'] == x['related'])
        related = f'<p class="related"><strong>Related research:</strong> {link("publications.html#"+paper["id"],paper["title"])}.</p>'
    image_src = x.get('image_url') or ('assets/' + x['image'])
    interactive = '''<div class="demo"><div class="demo-heading"><h3>Explore a Doppler response</h3><span>Interactive illustration</span></div><p>Change a point target’s radial velocity to see its Doppler peak shift.</p><label for="velocity">Radial velocity <output id="velocity-value" for="velocity">3.0 m/s</output></label><input id="velocity" type="range" min="-10" max="10" value="3" step="0.1"><svg id="doppler-demo" viewBox="0 0 760 240" role="img" aria-labelledby="demo-title demo-desc"><title id="demo-title">Illustrative Doppler response</title><desc id="demo-desc">A point target peak plotted against velocity, from minus ten to ten metres per second.</desc><g id="demo-grid"></g><path id="demo-path" fill="none" stroke="#187c81" stroke-width="3"/><text x="380" y="233" text-anchor="middle">Radial velocity (m/s)</text></svg><p class="small">Analytical, normalized sinc-squared response for a single point target, shown as an interactive concept illustration.</p><noscript><p>Enable JavaScript to use the velocity slider.</p></noscript></div>''' if x.get('interactive') else ''
    project_content += f'''<article id="{x['id']}" class="project-detail"><div class="project-heading"><p class="eyebrow">{e(x['subtitle'])}</p><h2>{e(x['title'])}</h2>{tags(x['tags'])}</div><div class="project-body"><div><h3>Abstract</h3><p>{e(x['abstract'])}</p><h3 class="subheading">What’s inside</h3><ul class="feature-list">{''.join('<li>'+e(d)+'</li>' for d in x['details'])}</ul><div class="resource-links">{link(x['project_url'],'Project webpage','button') if x.get('project_url') else ''}{link(x['repo'],'View repository','resource-link' if x.get('project_url') else 'button')}{link(x['results'],'Reconstruction visualizations','resource-link') if x.get('results') else ''}</div></div><figure class="project-figure"><a href="{e(image_src)}" aria-label="Open full-size visualization: {e(x['title'])}"><img src="{e(image_src)}" alt="{e(x['alt'])}" width="{x.get('image_width',840)}" height="{x.get('image_height',520)}" loading="lazy"></a><figcaption>{e(x['caption'])}</figcaption></figure></div>{related}{interactive}</article>'''
render('projects.html','Projects',project_content)

background = read('background')
fhr = background['fhr']
areas = ''
for area in fhr['areas']:
    references = '<p class="research-links">' + '<span aria-hidden="true"> · </span>'.join(link(ref['url'], ref['label'], new_tab=True) for ref in area['links']) + '</p>' if area['links'] else ''
    areas += f'<div class="research-area"><h4>{e(area["title"])}</h4><p>{e(area["description"])}</p>{references}</div>'
def entry_affiliation(institution, location):
    return f'<p class="entry-affiliation"><span class="role-institution">{e(institution)}</span><span class="role-meta">{e(location)}</span></p>'
def earlier_role(role):
    department = '<p class="role-department">' + e(role['department']) + '</p>' if role.get('department') else ''
    return f'<article class="earlier-role background-entry"><p class="dates">{e(role["dates"])}</p><div class="timeline-content"><h3>{e(role["role"])}</h3>{entry_affiliation(role["institution"], role["location"])}{department}<p class="entry-description">{e(role["description"])}</p></div></article>'
earlier = ''.join(earlier_role(role) for role in background['earlier'])

education = ''
for degree in background['education']:
    focus = '<p class="degree-focus"><strong>Focus areas:</strong> ' + e(degree['focus']) + '</p>' if degree.get('focus') else ''
    education += f'<article class="academic-entry background-entry"><p class="dates">{e(degree["dates"])}</p><div class="timeline-content"><h3>{e(degree["degree"])}</h3>{entry_affiliation(degree["institution"], degree["location"])}{focus}</div></article>'
expertise = ''.join(f'<div class="expertise-entry"><dt>{e(category)}</dt><dd><ul class="expertise-tags">'+''.join(f'<li>{e(skill)}</li>' for skill in skills)+'</ul></dd></div>' for category, skills in background['expertise'].items())
cv = heading('Professional experience & technical expertise', 'Professional Background', 'Applied research in radar sensing, signal processing and machine learning.') + f'''<div class="professional-background">
<section id="experience" class="background-section-block" aria-labelledby="experience-title"><h2 id="experience-title">Professional Experience</h2>
<article class="featured-role background-entry"><p class="dates">{e(fhr['dates'])}</p><div class="timeline-content"><header><h3>{e(fhr['role'])}</h3><p class="role-institution">{e(fhr['institution'])}</p><p class="role-department">{e(fhr['department'])}</p><p class="role-meta">{e(fhr['location'])}</p></header><p class="role-summary">{e(fhr['summary'])}</p><div class="research-areas">{areas}</div></div></article></section>
<section class="background-section-block" aria-labelledby="earlier-title"><h2 id="earlier-title">Earlier Professional Experience</h2>{earlier}</section>
<section id="education" class="background-section-block" aria-labelledby="education-title"><h2 id="education-title">Education</h2>{education}</section>
<section id="skills" class="background-section-block" aria-labelledby="expertise-title"><h2 id="expertise-title">Technical Expertise</h2><dl class="expertise-list">{expertise}</dl></section>
</div>'''
render('cv.html','Professional Background',cv)
shutil.copytree(ROOT/'assets',OUT/'assets',dirs_exist_ok=True)
shutil.copytree(ROOT/'web',OUT/'assets',dirs_exist_ok=True)
shutil.copytree(ROOT/'projects',OUT/'projects',dirs_exist_ok=True)
shutil.copytree(ROOT/'redirects',OUT,dirs_exist_ok=True)
(OUT/'.nojekyll').touch()
(OUT/'assets'/'citations').mkdir(exist_ok=True)
for x in pubs:
    (OUT/'assets'/'citations'/(x['id']+'.bib')).write_text(x['bibtex']+'\n')
(OUT/'assets'/'publications.bib').write_text('\n\n'.join(x['bibtex'] for x in pubs)+'\n')
print('Built 4 portfolio pages and standalone project pages in '+str(OUT))
