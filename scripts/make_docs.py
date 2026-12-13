"""
Gera as imagens da loja (promo/) e os guias em PDF (guide/), a partir das capturas do Studio em promo/raw/.
Uso: python scripts/make_docs.py   (usa o Microsoft Edge)
"""
import pathlib
import subprocess
import tempfile

BASE = pathlib.Path(__file__).resolve().parent.parent
PROMO, GUIDE, RAW = BASE / "promo", BASE / "guide", BASE / "promo" / "raw"
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
FONT = "font-family:'Segoe UI',Arial,sans-serif"
INK, TEAL, GREY = "#1d2b30", "#16626c", "#5b686c"

# imagem: recorte 16:9 da captura de 1247 x 764 (x, y, largura)
SHOTS = {
    "aerial": (0, 40, 1247), "entrance": (0, 40, 1247), "ambulance": (0, 4, 1247), "helipad": (0, 63, 1247),
    "lobby": (0, 20, 1247), "waiting": (0, 30, 1247), "treatment": (0, 20, 1247), "trauma": (0, 10, 1247),
    "ct": (0, 10, 1247), "pharmacy": (0, 30, 1247), "cafe": (0, 10, 1247), "room": (0, 20, 1247),
    "icu": (0, 10, 1247), "operating": (0, 10, 1247), "nurses": (0, 40, 1247), "elevator": (0, 40, 1247),
}


def uri(path):
    return path.resolve().as_uri()


def edge(html, args):
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        page = pathlib.Path(tmp) / "page.html"
        page.write_text(html, encoding="utf-8")
        subprocess.run([EDGE, "--headless", "--disable-gpu", "--hide-scrollbars", "--allow-file-access-from-files",
                        f"--user-data-dir={tmp}\\profile", *args, uri(page)], check=True, capture_output=True, timeout=120)


def crop(name, w, h=None, extra=""):
    x, y, cw = SHOTS[name]
    k = w / cw
    h = h or round(w * 9 / 16)
    return (f"<div style=\"width:{w}px;height:{h}px;background:url('{uri(RAW / (name + '.jpg'))}') {-x * k:.1f}px {-y * k:.1f}px/{1247 * k:.1f}px auto no-repeat;{extra}\"></div>")


def png(name, body, w, h, css=""):
    edge(f"<meta charset=utf-8><style>*{{margin:0;box-sizing:border-box}}body{{width:{w}px;height:{h}px;overflow:hidden;{FONT}}}{css}</style>{body}",
         [f"--screenshot={PROMO / name}", f"--window-size={w},{h}"])
    print("Imagem:", name)


def cover():
    chips = "".join(f"<span>{c}</span>" for c in ("Fully furnished", "Working elevator", "Doors, curtains and beds", "2 floors + helipad"))
    body = (f"<div class=bg style=\"background-image:url('{uri(RAW / 'overview.jpg')}')\"></div><div class=top><h1>American Hospital</h1><p>Ready-to-use building for Roblox</p></div>"
            f"<div class=chips>{chips}</div><div class=strip>{''.join(crop(n, 456) for n in ('room', 'operating', 'icu', 'lobby'))}</div>")
    css = (f".bg{{position:absolute;inset:0 0 270px;background-size:1920px auto;background-position:0 -24px}}"
           f".top{{position:absolute;left:0;top:0;width:1920px;padding:44px 64px 90px;background:linear-gradient(rgba(8,32,40,.86),rgba(8,32,40,0));color:#fff}}"
           f"h1{{font-size:118px;line-height:1;font-weight:800;letter-spacing:-2px}}p{{font-size:40px;margin-top:10px}}"
           f".chips{{position:absolute;left:0;bottom:270px;width:1920px;background:{TEAL};color:#fff;display:flex;justify-content:space-around;font-size:34px;font-weight:600;padding:14px 20px}}"
           f".strip{{position:absolute;left:0;bottom:0;width:1920px;height:270px;background:#fff;display:flex;gap:16px;padding:7px 24px}}")
    png("cover.png", body, 1920, 1080, css)


def grid(title, names, file):
    cells = "".join(f"<figure>{crop(n, 596)}<b>{label}</b></figure>" for n, label in names)
    png(file, f"<h1>{title}</h1><main>{cells}</main>", 1920, 950,
        f"body{{background:#f3f6f6;color:{INK};padding:36px 40px}}h1{{font-size:56px;margin-bottom:22px}}main{{display:grid;grid-template-columns:repeat(3,596px);gap:22px 26px}}b{{display:block;font-size:30px;margin-top:8px;color:{TEAL}}}")


TEXT = {
    "en": dict(
        file="Hospital_Guide_EN.pdf", lang="en", title="American Hospital for Roblox", sub="User guide &middot; Ridgeview Medical Center, version 1.0",
        intro="A furnished two-floor hospital with parking, ambulance bay, rooftop and helipad. Doors, elevator, bed curtains and patient beds already work. You don't need to write any code to use it.",
        sections=[
            ("Getting started", "ol", [
                "Open your place in Roblox Studio.",
                "In the Explorer, right-click <b>Workspace</b>, choose <b>Insert from File</b> and select <b>RidgeviewHospital.rbxm</b>. You can also drag the file into the 3D view.",
                "A model named <b>Hospital</b> appears. The lot is about <b>226 &times; 201 studs</b>, the street side faces &minus;Z, and the ground floor is at <b>Y = 0</b>.",
                "The model brings its own ground. Delete your Baseplate, or lower it at least 2 studs, so the two surfaces don't flicker.",
                "Add a <b>SpawnLocation</b>. With the hospital in its original position, <b>&minus;24, 1, &minus;10</b> is right in front of the emergency entrance.",
                "Press Play and try the doors and the elevator."]),
            ("Moving the building", "ul", [
                "Select the top model, <b>Hospital</b>, and move or rotate the whole thing. Doors, elevator and curtains follow it.",
                "Don't move the <b>GroundFloor</b>, <b>SecondFloor</b>, <b>Exterior</b> or <b>Elevator</b> folders separately, and don't scale the model. The elevator and the curtains use positions measured from the <b>Hospital</b> pivot.",
                "Rotate it only around the Y axis."]),
            ("Lighting", "ul", [
                "The images were made with the values in the <b>LightingSetup</b> script, inside <b>Hospital</b>. It is turned off so it doesn't change your game.",
                "Turn on its <b>Enabled</b> property to apply the values when the game starts, or copy them to the <b>Lighting</b> service by hand to see them while you edit. They also use <b>LightingStyle</b> set to Realistic.",
                "On low graphics quality, Roblox simplifies the lights and the rooms look flatter than in the images.",
                "Room lights don't cast shadows, to save performance. They are inside the <b>CeilingLight</b> parts and the lamp models."]),
        ],
        map_h="What is in the building",
        map=[("Ground floor", "Emergency waiting room, lobby with reception, caf&eacute;, pharmacy, trauma room with 2 bays, treatment area with 6 bays, X-ray, CT scanner, control room, restrooms, storage, elevator and stairs."),
             ("Second floor", "8 patient rooms (201 to 208) with private bathrooms, ICU with 6 beds, 2 operating rooms, 2 prep rooms, nurses' station, supplies, staff room, linen room, elevator and stairs."),
             ("Roof", "Helipad with lights, safety net and windsock, ramp, air-conditioning units and the stair and elevator house."),
             ("Outside", "Main and emergency entrances, covered ambulance bay with 2 parked ambulances, 11 parking spaces (2 accessible), driveway, trees, street lamps, benches and signs.")],
        work_h="What works, and how to change it",
        work=("Feature", "In the game", "From your scripts or the Properties window"),
        rows=[("Doors", "52 door leaves open and close with <b>E</b>. The glass entrances open by themselves.", "Attribute <code>Open</code> on each door model. Set it while editing to choose how the door starts. Double doors move together. Speed and sensor distance are at the top of <b>DoorController</b>."),
              ("Elevator", "Call it with <b>F</b> in the hall. Inside, <b>E</b> is floor 1, <b>R</b> is floor 2 and <b>T</b> is the roof.", "<code>workspace.Hospital.Elevator:SetAttribute(\"Call\", 2)</code>. The <code>Floor</code> attribute tells where it is. Waiting time is <code>STAY</code> in <b>ElevatorController</b>."),
              ("Curtains", "20 curtains close and open with <b>E</b>.", "Attribute <code>Closed</code> on each <b>Curtain</b> model."),
              ("Beds", "On the 14 patient beds, <b>E</b> changes the backrest (0&deg;, 30&deg;, 60&deg;) and <b>R</b> raises or lowers the bed.", "Attributes <code>Back</code> (0 to 60) and <code>Raised</code> on each <b>HospitalBed</b> model.")],
        after="Every prompt is a regular ProximityPrompt, so touch and gamepad players get a button too. Change attributes from server scripts, so that every player sees the result.",
        sections2=[
            ("Making it yours", "ul", [
                "<b>Wall, floor and ceiling colors:</b> they are regular parts, in the <b>Walls</b>, <b>Floors</b>, <b>Trim</b> and <b>Ceilings</b> folders. Change Color and Material freely.",
                "<b>Furniture:</b> every piece is its own model in the <b>Furniture</b> folders. Move, copy or delete any of them, except <b>Curtain</b> models, which only work in their place, and <b>elevator_call_button</b>.",
                "<b>Hospital name:</b> the name is part of the sign models and textures, so it can't be typed over. Delete <b>sign_hospital_name</b>, <b>monument_sign</b> (both in Exterior &gt; Signs) and <b>sign_logo</b> (GroundFloor &gt; Signs) and put your own in place. The two ambulances and the helipad also show the name.",
                "<b>Prompt language:</b> search the scripts for <code>\"Open\"</code>, <code>\"Close\"</code>, <code>\"Raise bed\"</code> and <code>\"Lower bed\"</code>. The other texts are in the ProximityPrompts themselves.",
                "<b>Keep a door locked:</b> set <code>Open</code> to false and delete its ProximityPrompt. In a double door, do it on both leaves."]),
            ("Performance", "ul", [
                "The model has about 5,600 instances. Keep <b>StreamingEnabled</b> turned on in Workspace, especially for phones. The scripts were tested with it.",
                "To make it lighter, start by deleting trees, gurneys, waiting chairs and <b>vitals_monitor</b> models in areas your players don't use."]),
            ("Good to know", "ul", [
                "Chairs, sofas and beds have no Seat. Add your own if you want players to sit or lie down.",
                "The medical machines, vending machines, faucets and ambulances are decoration. The ambulances can't be driven.",
                "There are no doctors, patients or other characters.",
                "For NPCs that use PathfindingService, set <code>AgentRadius = 1</code>. With larger values they may not find a way into some rooms.",
                "The elevator doesn't leave while someone is standing in the doorway.",
                "All signs are in English. The hospital is fictional."]),
            ("Files and license", "ul", [
                "<b>Roblox/RidgeviewHospital.rbxm</b> is the complete hospital. The meshes and images it uses are hosted on Roblox, so you don't need to upload anything.",
                "<b>SourceMeshes</b> has the furniture, signs and outdoor models as FBX, with their textures, for editing in Blender or another 3D program. Walls and floors are Roblox parts and are only in the .rbxm.",
                "You can use the hospital in any number of your own games, free or paid. You can't resell or share the files. See <b>LICENSE_EN.txt</b>."]),
        ],
        pics=("Patient room", "Intensive care", "Operating room", "Elevator")),
    "pt": dict(
        file="Hospital_Guia_PT.pdf", lang="pt-BR", title="Hospital americano para Roblox", sub="Guia de uso &middot; Ridgeview Medical Center, vers&atilde;o 1.0",
        intro="Um hospital mobiliado de dois andares, com estacionamento, baia de ambulâncias, telhado e heliponto. Portas, elevador, cortinas e camas já funcionam. Você não precisa programar nada para usar.",
        sections=[
            ("Primeiros passos", "ol", [
                "Abra o seu lugar no Roblox Studio.",
                "No Explorador, clique com o botão direito em <b>Workspace</b>, escolha a opção de inserir a partir de um arquivo (<b>Insert from File</b>) e selecione <b>RidgeviewHospital.rbxm</b>. Também dá para arrastar o arquivo para a janela 3D.",
                "Aparece um modelo chamado <b>Hospital</b>. O terreno tem cerca de <b>226 &times; 201 studs</b>, a rua fica do lado &minus;Z e o térreo fica em <b>Y = 0</b>.",
                "O modelo já traz o próprio chão. Apague a Baseplate, ou abaixe-a pelo menos 2 studs, para as duas superfícies não piscarem.",
                "Coloque um <b>SpawnLocation</b>. Com o hospital na posição original, <b>&minus;24, 1, &minus;10</b> fica bem em frente à entrada da emergência.",
                "Inicie o jogo e teste as portas e o elevador."]),
            ("Como mover o prédio", "ul", [
                "Selecione o modelo principal, <b>Hospital</b>, e mova ou gire tudo junto. Portas, elevador e cortinas acompanham.",
                "Não mova separadamente as pastas <b>GroundFloor</b>, <b>SecondFloor</b>, <b>Exterior</b> e <b>Elevator</b>, nem mude a escala do modelo. O elevador e as cortinas usam posições medidas a partir do pivô de <b>Hospital</b>.",
                "Gire somente no eixo Y."]),
            ("Iluminação", "ul", [
                "As imagens foram feitas com os valores do script <b>LightingSetup</b>, dentro de <b>Hospital</b>. Ele vem desligado para não mudar o seu jogo.",
                "Ligue a propriedade <b>Enabled</b> dele para aplicar os valores quando o jogo começar, ou copie os valores para o serviço <b>Lighting</b> para ver o resultado enquanto edita. Elas também usam <b>LightingStyle</b> em Realistic.",
                "Com a qualidade gráfica baixa, o Roblox simplifica as luzes e as salas ficam mais uniformes que nas imagens.",
                "As luzes das salas não projetam sombra, para poupar desempenho. Elas ficam nas partes <b>CeilingLight</b> e nos modelos de luminária."]),
        ],
        map_h="O que há no prédio",
        map=[("Térreo", "Sala de espera da emergência, saguão com recepção, café, farmácia, sala de trauma com 2 leitos, atendimento com 6 leitos, raio-X, tomografia, sala de comando, banheiros, depósito, elevador e escada."),
             ("2º andar", "8 quartos (201 a 208) com banheiro, UTI com 6 leitos, 2 salas de cirurgia, 2 salas de preparo, posto de enfermagem, materiais, copa da equipe, rouparia, elevador e escada."),
             ("Telhado", "Heliponto com luzes, rede de proteção e biruta, rampa, aparelhos de ar e a casa da escada e do elevador."),
             ("Área externa", "Entrada principal e da emergência, baia coberta com 2 ambulâncias paradas, 11 vagas (2 acessíveis), via interna, árvores, postes, bancos e placas.")],
        work_h="O que funciona e como ajustar",
        work=("Recurso", "No jogo", "Nos seus scripts ou na janela Propriedades"),
        rows=[("Portas", "52 folhas abrem e fecham com <b>E</b>. As entradas de vidro abrem sozinhas.", "Atributo <code>Open</code> em cada modelo de porta. Mude-o na edição para escolher como a porta começa. Portas duplas andam juntas. A velocidade e a distância do sensor ficam no começo do <b>DoorController</b>."),
              ("Elevador", "Chame com <b>F</b> no corredor. Dentro, <b>E</b> é o térreo, <b>R</b> é o 2º andar e <b>T</b> é o telhado.", "<code>workspace.Hospital.Elevator:SetAttribute(\"Call\", 2)</code>. O atributo <code>Floor</code> diz onde ele está. O tempo de espera é <code>STAY</code>, no <b>ElevatorController</b>."),
              ("Cortinas", "20 cortinas fecham e abrem com <b>E</b>.", "Atributo <code>Closed</code> em cada modelo <b>Curtain</b>."),
              ("Camas", "Nas 14 camas de paciente, <b>E</b> muda o encosto (0&deg;, 30&deg;, 60&deg;) e <b>R</b> sobe ou desce a cama.", "Atributos <code>Back</code> (0 a 60) e <code>Raised</code> em cada modelo <b>HospitalBed</b>.")],
        after="Todos os avisos são ProximityPrompts comuns, então quem joga no celular ou no controle também recebe um botão. Mude os atributos por scripts do servidor, para todos os jogadores verem o resultado.",
        sections2=[
            ("Como personalizar", "ul", [
                "<b>Cores de paredes, pisos e forro:</b> são partes comuns, nas pastas <b>Walls</b>, <b>Floors</b>, <b>Trim</b> e <b>Ceilings</b>. Mude a cor e o material à vontade.",
                "<b>Móveis:</b> cada um é um modelo separado, nas pastas <b>Furniture</b>. Mova, copie ou apague qualquer um, menos os modelos <b>Curtain</b>, que só funcionam no lugar deles, e o <b>elevator_call_button</b>.",
                "<b>Nome do hospital:</b> ele faz parte dos modelos e das texturas das placas, então não dá para digitar outro por cima. Apague <b>sign_hospital_name</b>, <b>monument_sign</b> (os dois em Exterior &gt; Signs) e <b>sign_logo</b> (GroundFloor &gt; Signs) e coloque os seus no lugar. As duas ambulâncias e o heliponto também mostram o nome.",
                "<b>Idioma dos avisos:</b> procure nos scripts <code>\"Open\"</code>, <code>\"Close\"</code>, <code>\"Raise bed\"</code> e <code>\"Lower bed\"</code>. Os outros textos ficam nos próprios ProximityPrompts.",
                "<b>Porta trancada:</b> deixe <code>Open</code> em falso e apague o ProximityPrompt dela. Em porta dupla, faça isso nas duas folhas."]),
            ("Desempenho", "ul", [
                "O modelo tem cerca de 5.600 instâncias. Deixe <b>StreamingEnabled</b> ligado no Workspace, principalmente por causa dos celulares. Os scripts foram testados com ele.",
                "Para deixar mais leve, comece apagando árvores, macas, cadeiras de espera e modelos <b>vitals_monitor</b> nas áreas que os jogadores não usam."]),
            ("Bom saber", "ul", [
                "Cadeiras, sofás e camas não têm assento (Seat). Coloque os seus se quiser que os jogadores sentem ou deitem.",
                "Aparelhos médicos, máquinas de venda, torneiras e ambulâncias são decoração. As ambulâncias não podem ser dirigidas.",
                "Não há médicos, pacientes nem outros personagens.",
                "Para NPCs que usam o PathfindingService, use <code>AgentRadius = 1</code>. Com valores maiores, eles podem não achar caminho até algumas salas.",
                "O elevador não sai enquanto houver alguém parado na porta.",
                "Todas as placas estão em inglês. O hospital é fictício."]),
            ("Arquivos e licença", "ul", [
                "<b>Roblox/RidgeviewHospital.rbxm</b> é o hospital completo. As malhas e imagens ficam hospedadas no Roblox, então você não precisa enviar nada.",
                "<b>SourceMeshes</b> traz os móveis, as placas e os modelos externos em FBX, com as texturas, para editar no Blender ou em outro programa 3D. Paredes e pisos são partes do Roblox e só existem no .rbxm.",
                "Você pode usar o hospital em quantos jogos seus quiser, gratuitos ou pagos. Não pode revender nem compartilhar os arquivos. Veja <b>LICENSE_PT.txt</b>."]),
        ],
        pics=("Quarto", "UTI", "Sala de cirurgia", "Elevador")),
}


def guide(t):
    def block(title, tag, items):
        return f"<h2>{title}</h2><{tag}>" + "".join(f"<li>{i}</li>" for i in items) + f"</{tag}>"

    rows = "".join(f"<tr><td><b>{a}</b><td>{b}<td>{c}" for a, b, c in t["rows"])
    plan = "".join(f"<tr><td><b>{a}</b><td>{b}" for a, b in t["map"])
    pics = "".join(f"<div><img src='{uri(PROMO / (n + '.png'))}'>{label}</div>" for n, label in zip(("room", "icu", "operating", "elevator"), t["pics"]))
    return f"""<!doctype html><html lang={t['lang']}><meta charset=utf-8><title>{t['title']}</title><style>
@page{{size:A4;margin:15mm 17mm}}*{{box-sizing:border-box}}body{{{FONT};color:{INK};font-size:10.3pt;line-height:1.43;margin:0}}
h1{{font-size:27pt;line-height:1.1;margin:0}}.sub{{font-size:12pt;color:{TEAL};margin:1mm 0 4mm}}h2{{font-size:14pt;color:{TEAL};margin:5.5mm 0 1.8mm;break-after:avoid}}
.hero{{width:100%;display:block;margin-bottom:4mm}}ul,ol{{margin:0;padding-left:6mm}}li{{margin-bottom:1.2mm;break-inside:avoid}}p{{margin:0 0 2mm}}
table{{border-collapse:collapse;width:100%}}th,td{{text-align:left;vertical-align:top;padding:1.5mm 2mm;border-bottom:.3mm solid #cfd9da}}th{{border-bottom:.5mm solid {TEAL}}}td:first-child{{white-space:nowrap}}tr{{break-inside:avoid}}
code{{font-family:Consolas,monospace;font-size:9.4pt}}.page{{break-before:page}}.page h2:first-child{{margin-top:0}}.after{{margin-top:3mm}}
.pics{{display:grid;grid-template-columns:1fr 1fr;gap:3mm 4mm;margin-top:5mm;break-inside:avoid;font-size:9pt;color:{GREY}}}.pics img{{width:100%;display:block}}</style>
<img class=hero src='{uri(PROMO / "aerial.png")}'><h1>{t['title']}</h1><div class=sub>{t['sub']}</div><p>{t['intro']}</p>{block(*t['sections'][0])}
<section class=page>{''.join(block(*s) for s in t['sections'][1:])}<h2>{t['map_h']}</h2><table>{plan}</table></section>
<section class=page><h2>{t['work_h']}</h2><table><tr>{''.join(f'<th>{c}' for c in t['work'])}{rows}</table><p class=after>{t['after']}</p><div class=pics>{pics}</div></section>
<section class=page>{''.join(block(*s) for s in t['sections2'])}</section></html>"""


GUIDE.mkdir(exist_ok=True)
for n in SHOTS:
    png(n + ".png", crop(n, 1600), 1600, 900)
cover()
grid("Ground floor", [("lobby", "Lobby and reception"), ("waiting", "Emergency waiting room"), ("treatment", "Treatment area"), ("trauma", "Trauma room"), ("ct", "CT scanner"), ("cafe", "Caf&eacute;")], "rooms_1.png")
grid("Second floor and roof", [("room", "8 patient rooms"), ("icu", "Intensive care"), ("operating", "2 operating rooms"), ("nurses", "Nurses' station"), ("helipad", "Helipad"), ("ambulance", "Ambulance bay")], "rooms_2.png")
for t in TEXT.values():
    out = GUIDE / t["file"]
    edge(guide(t), [f"--print-to-pdf={out}", "--no-pdf-header-footer"])
    print("Guia:", out.name, out.stat().st_size)
