Build
docker build -t buffcalc-ocr .

Run
docker run -p 8080:8080 buffcalc-ocr

gcloud config set project aoem-buffcalc

gcloud run deploy buffcalc-ocr --source . --region europe-west1 --allow-unauthenticated --memory 1Gi --cpu 1

.\.venv\Scripts\activate

 python test_db.py
 python web/app.py  

firebase emulators:start --import=./firebase-data --export-on-exit
  --project aoem-buffcalc
npx kill-port 3000 8080 9000 5001 5000 9199
 
python -m flask run

 Running: C:\Python\Python312\python.exe -m venv .venv




docker rm -f $(docker ps -aq --filter "name=supabase")    
docker ps -a --filter "name=supabase"   


3 attackers on point fills the indicator top of your screen (moves cart) 3x the speed before the defender waking up from the DEAD run up the hill can get on point to Contest and make it Stop!

⚠️ 6. skill_service.py — untyped function notes

❌ 7. preload_icons.py — Module has no attribute DATABASE_URL
Your config/settings.py

❌ 8. comparison_pipeline.py:49 — Too many arguments for extract_skills_from_image

❌ 9–10. VisionContext + VisionPipeline — incompatible default for config

❌ 11. app/routes/vision.py — VisionPipeline has no attribute classify_screenshot

❌ 12. app/routes/skills.py — identify_skill_name expects DatabaseContext, got Optional

❌ 13. debug.py — VisionPipeline has no attribute detect_comparison_region

❌ 14. ocr.py — Statement is unreachable

print('w', edges.right - edges.left)
Mobile Screenshot Vertical Edges: w 1218
Tablet Screenshot Vertical Edges: w 1830


1 x
def detect_tab_strip_bounds(profile, left, right):
    tab_top, tab_bottom = detect_tab_strip_bounds_raw(profile)
    if tab_top is None:
        return None
    return Bounds(left, tab_top, right, tab_bottom)


2 x
def detect_button_bounds_in_strip(tab_strip) -> Bounds | None:
    arr = np.array(tab_strip.convert("L"), dtype=np.int32)
    grad = np.abs(np.diff(arr, axis=0))
    row_strength = grad.sum(axis=1)

    kernel = np.ones(7) / 7
    smoothed = np.convolve(row_strength, kernel, mode="same")

    threshold = smoothed.max() * 0.4
    strong = np.where(smoothed > threshold)[0]

    if len(strong) == 0:
        return None

    top = strong[0]
    bottom = strong[-1]

    return Bounds(
        left=0,
        top=top,
        right=tab_strip.width,
        bottom=bottom
    )

3
def segment_tab_buttons(tab_strip, button_bounds: Bounds, tabs=4, pad_ratio=0.10):
    w = tab_strip.width
    tab_width = w // tabs

    segments = []
    bounds = []

    inner_width = int(tab_width * (1 - 2 * pad_ratio))
    offset = int(tab_width * pad_ratio)

    for i in range(tabs):
        x0 = i * tab_width + offset
        x1 = x0 + inner_width

        b = Bounds(
            left=x0,
            top=button_bounds.top,
            right=x1,
            bottom=button_bounds.bottom
        )

        bounds.append(b)
        segments.append(b.crop(tab_strip))

    return segments, bounds

4
from PIL import ImageDraw

def draw_tab_strip_overlay(full_img, tab_strip_bounds: Bounds, button_bounds: Bounds, tab_segments_bounds, selected_idx, save_path):
    overlay = full_img.copy()
    draw = ImageDraw.Draw(overlay)

    # Tab strip region
    draw.rectangle(tab_strip_bounds.as_tuple(), outline="cyan", width=3)

    # Button bounds (convert local → global)
    btn_global = button_bounds.shift(
        dx=tab_strip_bounds.left,
        dy=tab_strip_bounds.top
    )
    draw.rectangle(btn_global.as_tuple(), outline="yellow", width=2)

    # Tab segments
    for i, local_b in enumerate(tab_segments_bounds):
        gb = local_b.shift(
            dx=tab_strip_bounds.left,
            dy=tab_strip_bounds.top
        )
        color = "red" if i == selected_idx else "white"
        draw.rectangle(gb.as_tuple(), outline=color, width=2)

    overlay.save(save_path)

5 x
def detect_comparison_subtype(img, panel_bounds, edges, results_dir, fname):

    profile = scan_horizontal_edges_full(img, edges.left, edges.right)

    tab_strip_bounds = detect_tab_strip_bounds(profile, edges.left, edges.right)
    if tab_strip_bounds is None:
        return "unknown"

    tab_strip = tab_strip_bounds.crop(img)
    tab_strip.save(os.path.join(results_dir, f"{fname}_tab_strip.png"))

    button_bounds = detect_button_bounds_in_strip(tab_strip)
    if button_bounds is None:
        return "unknown"

    segments, seg_bounds = segment_tab_buttons(tab_strip, button_bounds, tabs=4)

    brightness = []
    for i, seg in enumerate(segments):
        seg.save(os.path.join(results_dir, f"{fname}_tab_button_{i}.png"))
        brightness.append(np.array(seg.convert("L")).mean())

    selected_idx = int(np.argmax(brightness))

    draw_tab_strip_overlay(
        full_img=img,
        tab_strip_bounds=tab_strip_bounds,
        button_bounds=button_bounds,
        tab_segments_bounds=seg_bounds,
        selected_idx=selected_idx,
        save_path=os.path.join(results_dir, f"{fname}_tab_overlay.png")
    )

    return ["lineup", "details", "stats", "buffs"][selected_idx]





draw_full_comparison_overlay
looks_like_comparison











img (1218, 861)
panel_top 98
Bounds(left=0, top=95, right=860, bottom=102)

header 100
Bounds(left=0, top=99, right=860, bottom=102)

tab_row 
0 = 239
1 = 285
Bounds(left=0, top=235, right=860, bottom=243)

panel_bottom 833
Bounds(left=0, top=830, right=860, bottom=836)

panel_top ≈ 96–101
tab_row ≈ (138–143, 236–242)
panel_bottom ≈ 282–288 or deeper depending on screenshot



ImageGeometry(
    panel_top=98, 
    panel_top_bounds=Bounds(left=0, top=95, right=860, bottom=102),
    
    header=100,
    header_bounds=Bounds(left=0, top=99, right=860, bottom=102),
    
    header_bottom=102,
    header_bottom_bounds=Bounds(left=0, top=101, right=860, bottom=103),
    
    tab_row=(239, 285),
    tab_row_bounds=Bounds(left=0, top=235, right=860, bottom=243),
    
    panel_bottom=833,
    panel_bottom_bounds=Bounds(left=0, top=830, right=860, bottom=836)
)




ImageGeometry(
    panel_top=239,
    panel_top_bounds=Bounds(left=0, top=236, right=860, bottom=243),

    header=284,
    header_bounds=Bounds(left=0, top=281, right=860, bottom=288),

    header_bottom=307,
    header_bottom_bounds=Bounds(left=0, top=304, right=860, bottom=310),

    tab_row=(330, 381),
    tab_row_bounds=Bounds(left=0, top=320, right=860, bottom=340),

    panel_bottom=833, 
    panel_bottom_bounds=Bounds(left=0, top=830, right=860, bottom=836)
)

00 = panel top?
[np.int64(111), np.int64(112), np.int64(113), np.int64(114), np.int64(115), np.int64(116), np.int64(117)]
01 = header top?
[np.int64(165), np.int64(166), np.int64(167), np.int64(168), np.int64(169), np.int64(170), np.int64(171)]
02 =
[np.int64(236), np.int64(237), np.int64(238), np.int64(239), np.int64(240), np.int64(241), np.int64(242), np.int64(243)]



{
    'panel_top': 114, 
    'panel_top_bounds': Bounds(left=0, top=111, right=860, bottom=117),
    'header': 168,
    'header_bounds': Bounds(left=0, top=165, right=860, bottom=171),
    'header_bottom': 225,
    'header_bottom_bounds': Bounds(left=0, top=222, right=860, bottom=229),
    'tab_row': (239, 285),
    'tab_row_bounds': Bounds(left=0, top=235, right=860, bottom=243),
    'panel_bottom': 833,
    'panel_bottom_bounds': Bounds(left=0, top=830, right=860, bottom=836)
}

ribbon_top = 95-98
ribbon_bottom = 102-103
7px

panel_top = 114

middle_name_txt = 147 - middle name txt
unit_count_tops = 168

header_bottom = 223-229

tab_row_top = 235-239
tab_row_bottom = 285
50px

clusters 0 - decorative line [
    np.int64(95),
    np.int64(96),
    np.int64(97),
    np.int64(98),
    np.int64(99),
    np.int64(100), 
    np.int64(101),
    np.int64(102)
]
clusters 1 - panel_top & header_top [
    np.int64(111),
    np.int64(112),
    np.int64(113),
    np.int64(114),
    np.int64(115),
    np.int64(116),
    np.int64(117)
]

clusters 2 - header_bottom [
    np.int64(223),
    np.int64(224),
    np.int64(225),
    np.int64(226),
    np.int64(227),
    np.int64(228),
    np.int64(229)
]

{
    'panel_top': 114, 
    'panel_top_bounds': Bounds(left=0, top=111, right=860, bottom=117),

    'header_bottom': 226,
    'header_bottom_bounds': Bounds(left=0, top=223, right=860, bottom=229),

    'tab_row': (239, 285),
    'tab_row_bounds': Bounds(left=0, top=236, right=860, bottom=243),
    
    'panel_bottom': 833,
    'panel_bottom_bounds': Bounds(left=0, top=830, right=860, bottom=836)
}

CleanStrip(
    strip=<image size=1218x718>,
    strip_left=0,
    strip_right=1218,
    panel_top=115,
    panel_bottom=833,
    portrait_offset=26
)

{
    'panel_top': 114 => 0, 
    'panel_top_bounds': Bounds(left=0, top=111, right=860, bottom=117),

    'header_bottom': 226 - 'panel_top' = 112,
    'header_bottom_bounds': Bounds(left=0, top=223, right=860, bottom=229), 229-114 = 115

    'tab_row': (239, 285), - 114 = (125, 171)
    'tab_row_bounds': Bounds(left=0, top=236, right=860, bottom=243),
    
    'panel_bottom': 833 - 'panel_top' = 719,
    'panel_bottom_bounds': Bounds(left=0, top=830, right=860, bottom=836)
}




validated
'tab_row': (239, 285), - 114 = 
(125, 171)





125 - 171


filtered
00 =
[np.int64(122), np.int64(123), np.int64(124), np.int64(125), np.int64(126), np.int64(127), np.int64(128)]
01 =
[np.int64(166), np.int64(167), np.int64(168), np.int64(169), np.int64(170), np.int64(171), np.int64(172), np.int64(173)]
02


region.size = 
0 = 366
1 = 258
right_portrait_right_side != 361 => 334!

00 =
np.int64(328)
01 =
np.int64(329)
02 =
np.int64(330)
03 =
np.int64(331)
04 =
np.int64(332)
05 =
np.int64(333)
06 =
np.int64(334)
07 =
np.int64(335)
08 =
np.int64(336)
09 =
np.int64(337)
10 =
np.int64(338)
11 =
np.int64(339)
12 =
np.int64(340)


content_slice W, H
  SW = 1218
  SH = 861
def crop_portrait_detection_region(content_slice):
    W, H = content_slice.size
    region_top = 0
    region_bottom = int(H * 0.30)
    region_left = int(W * 0.70)
    region_right = W
    return content_slice.crop((region_left, region_top, region_right, region_bottom)), region_left

  portrait_right = 1191
   geom['right_portrait_right_side'] = 294 (SW - 294 = 924)

'right_portrait_right_side' =
294
'right_portrait_right_side_bounds' =
Bounds(left=250, top=0, right=339, bottom=365)
special variables
function variables
bottom =
365
left =
250
right =
339
top =
0
  panel_top = 115
  panel_bottom = 833
  portrait_offset = 27

right_strip W, H
 W = 27
 H = 718 (panel_bottom - panel_top)

0 =
PhaseResult(name='header', value=112, score=0.6000000000000001)
1 =
PhaseResult(name='tab_row', value=(125, 169), score=0.6000000000000001)
2 =
PhaseResult(name='content', value=(217, 693), score=0.6000000000000001)
len() =
3



 portrait_right != 1215






 Tablet - W=2304, H=1440
 
 this is weird, same screenshot
 Phone - W=1836, H=870
 Phone - W=1818, H=861 <- current shown

def determine_panel_edges(screenshot: Image.Image) -> tuple[CleanStrip, VerticalEdges]:
    W, H = screenshot.size # base (mobile) - (1818, 861)

    # 1. Detect left/right edges
    vertical_edges = detect_vertical_edges_global(screenshot)

    # 2. Detect container top (decorative line above panel)
    container_top_geom = detect_container_top(screenshot, vertical_edges)

    container_top = container_top_geom["container_top"]
    # 3. Initialize panel bounds
    panel_bounds = PanelBounds(
        left=vertical_edges.left,
        right=vertical_edges.right,
        top=container_top,
        bottom= H # refined later by geometry
    )

    container_slice = panel_bounds.crop(screenshot)
    clean = prepare_comparison_strip(container_slice)

    panel_bounds.bottom = clean.panel_bounds.bottom # .panel_bottom
    return clean, vertical_edges

CONTAINER
---------------------------
 container_top_tablet (decorative line above panel) - ~220 (221)
 container_top_bounds_tablet -
    Bounds(left=0, top=219, right=287, bottom=223) 
    panel_bounds = PanelBounds(top=221, left=235, right=2065, bottom=1440)

 container_top_phone - ~100 (99)
 container_top_bounds_phone -
    Bounds(left=0, top=97, right=171, bottom=101)
    panel_bounds = PanelBounds(top=99, left=298, right=1516, bottom=861)


def prepare_comparison_strip(container_slice: Image.Image ) -> CleanStrip:

    W, H = container_slice.size
    panel_top_geom = detect_panel_top(container_slice)
    panel_top = panel_top_geom["panel_top"] or None
    panel_bottom_data = detect_panel_bottom(container_slice) # + 50    
    panel_bottom_bounds: Bounds = panel_bottom_data["panel_bottom_bounds"]

    panel_bounds = PanelBounds(
        left=0,
        top=panel_top,
        right=W,
        bottom=panel_bottom_bounds.bottom
    )
    panel_slice = panel_bounds.crop(container_slice)


CONTAINER CONTENT
---------------------------
 panel_top_tablet - 21
 panel_top_bounds_tablet -
    Bounds(left=0, top=15, right=29, bottom=27)

 panel_top_phone - 14
 panel_top_bounds_phone -
    Bounds(left=0, top=9, right=29, bottom=19)
---------------------------
 panel_bounds_tablet
    PanelBounds(top=21, left=0, right=1830, bottom=1107)

 panel_bounds_phone
    PanelBounds(top=14, left=0, right=1218, bottom=737)

---------------------------
 panel_bottom_tablet - 1107 (bottom of content panel, actual panel_bottom is +10)
 panel_bottom_bounds_tablet
    Bounds(left=0, top=1065, right=1218, bottom=1107 (+10))

 panel_bottom_phone - 737 (actual bottom of panel, panel_bottom_tablet detects content panel bottom, 10px short)
 panel_bottom_bounds_phone
    Bounds(left=0, top=731, right=761, bottom=737)
---------------------------
 header_bounds_tablet -
 header_bounds_phone -


---------------------------
 tab_row_bounds_tablet -
 tab_row_bounds_phone -


---------------------------
 content_bounds_tablet -
 content_bounds_phone -



# #phone - sans mailbox - normalized (1218, 725)
clusters
00 =
[np.int64(184), np.int64(185), np.int64(186), np.int64(187), np.int64(188), np.int64(189), np.int64(190), np.int64(191)]
01 =
[np.int64(230)]
02 =
[np.int64(242), np.int64(243), np.int64(244), np.int64(245), np.int64(246), np.int64(247)]
03 =
[np.int64(253), np.int64(254), np.int64(255), np.int64(256), np.int64(257), np.int64(258), np.int64(259), np.int64(260)]
04 =
[np.int64(272), np.int64(273), np.int64(274), np.int64(275), np.int64(276), np.int64(277), np.int64(278), np.int64(279), np.int64(280), np.int64(281), np.int64(282), np.int64(283), np.int64(284), np.int64(285), np.int64(286), np.int64(287), np.int64(288), np.int64(289), np.int64(290)]
05 =
[np.int64(301), np.int64(302), np.int64(303), np.int64(304), np.int64(305), np.int64(306), np.int64(307), np.int64(308), np.int64(309), np.int64(310), np.int64(311)]
06 =
[np.int64(323), np.int64(324), np.int64(325), np.int64(326), np.int64(327), np.int64(328), np.int64(329), np.int64(330), np.int64(331), np.int64(332), np.int64(333), np.int64(334), np.int64(335), np.int64(336), np.int64(337), np.int64(338), np.int64(339), np.int64(340), np.int64(341)]
07 =
[np.int64(352), np.int64(353), np.int64(354), np.int64(355), np.int64(356), np.int64(357), np.int64(358), np.int64(359), np.int64(360), np.int64(361), np.int64(362)]
08 =
[np.int64(374), np.int64(375), np.int64(376), np.int64(377), np.int64(378), np.int64(379), np.int64(380), np.int64(381), np.int64(382), np.int64(383), np.int64(384), np.int64(385), np.int64(386), np.int64(387), np.int64(388), np.int64(389), np.int64(390), np.int64(391), np.int64(392)]
09 =
[np.int64(403), np.int64(404), np.int64(405), np.int64(406), np.int64(407), np.int64(408), np.int64(409), np.int64(410), np.int64(411), np.int64(412), np.int64(413)]
10 =
[np.int64(425), np.int64(426), np.int64(427), np.int64(428), np.int64(429), np.int64(430), np.int64(431), np.int64(432), np.int64(433), np.int64(434), np.int64(435), np.int64(436), np.int64(437), np.int64(438), np.int64(439), np.int64(440), np.int64(441), np.int64(442), np.int64(443)]
11 =
[np.int64(454), np.int64(455), np.int64(456), np.int64(457), np.int64(458), np.int64(459), np.int64(460), np.int64(461), np.int64(462), np.int64(463), np.int64(464)]
12 =
[np.int64(476), np.int64(477), np.int64(478), np.int64(479), np.int64(480), np.int64(481), np.int64(482), np.int64(483), np.int64(484), np.int64(485), np.int64(486), np.int64(487), np.int64(488), np.int64(489), np.int64(490), np.int64(491), np.int64(492), np.int64(493), np.int64(494)]
13 =
[np.int64(505), np.int64(506), np.int64(507), np.int64(508), np.int64(509), np.int64(510), np.int64(511), np.int64(512), np.int64(513), np.int64(514), np.int64(515), np.int64(517), np.int64(519), np.int64(520), np.int64(521), np.int64(522), np.int64(523)]
14 =
[np.int64(539), np.int64(541), np.int64(542), np.int64(543), np.int64(544)]
15 =
[np.int64(566), np.int64(567), np.int64(568), np.int64(569), np.int64(570), np.int64(571), np.int64(572), np.int64(573)]
16 =
[np.int64(577), np.int64(578), np.int64(579), np.int64(580), np.int64(581), np.int64(582), np.int64(583), np.int64(584)]
17 =
[np.int64(596), np.int64(597), np.int64(598), np.int64(599), np.int64(600), np.int64(601), np.int64(602), np.int64(603), np.int64(604), np.int64(605), np.int64(606), np.int64(607), np.int64(608), np.int64(609), np.int64(610), np.int64(611), np.int64(612), np.int64(613), np.int64(614)]
18 =
[np.int64(626), np.int64(627), np.int64(628), np.int64(629), np.int64(630), np.int64(631), np.int64(632), np.int64(633), np.int64(634)]
19 =
[np.int64(647), np.int64(648), np.int64(649), np.int64(650), np.int64(651), np.int64(652), np.int64(653), np.int64(654), np.int64(655), np.int64(656), np.int64(657), np.int64(658), np.int64(659), np.int64(660), np.int64(661), np.int64(662), np.int64(663), np.int64(664), np.int64(665), np.int64(666)]
20 =
[np.int64(670), np.int64(671)]
21 =
[np.int64(698), np.int64(699), np.int64(700), np.int64(701), np.int64(702), np.int64(703), np.int64(704), np.int64(705), np.int64(706), np.int64(707), np.int64(708), np.int64(709), np.int64(710), np.int64(711), np.int64(712), np.int64(713), np.int64(714), np.int64(715), np.int64(716)]
22 =
[np.int64(719), np.int64(720), np.int64(721), np.int64(722)]
len() =
23

filtered
00 =
[np.int64(184), np.int64(185), np.int64(186), np.int64(187), np.int64(188), np.int64(189), np.int64(190), np.int64(191)]
01 =
[np.int64(242), np.int64(243), np.int64(244), np.int64(245), np.int64(246), np.int64(247)]
02 =
[np.int64(253), np.int64(254), np.int64(255), np.int64(256), np.int64(257), np.int64(258), np.int64(259), np.int64(260)]
03 =
[np.int64(272), np.int64(273), np.int64(274), np.int64(275), np.int64(276), np.int64(277), np.int64(278), np.int64(279), np.int64(280), np.int64(281), np.int64(282), np.int64(283), np.int64(284), np.int64(285), np.int64(286), np.int64(287), np.int64(288), np.int64(289), np.int64(290)]
04 =
[np.int64(301), np.int64(302), np.int64(303), np.int64(304), np.int64(305), np.int64(306), np.int64(307), np.int64(308), np.int64(309), np.int64(310), np.int64(311)]
05 =
[np.int64(323), np.int64(324), np.int64(325), np.int64(326), np.int64(327), np.int64(328), np.int64(329), np.int64(330), np.int64(331), np.int64(332), np.int64(333), np.int64(334), np.int64(335), np.int64(336), np.int64(337), np.int64(338), np.int64(339), np.int64(340), np.int64(341)]
06 =
[np.int64(352), np.int64(353), np.int64(354), np.int64(355), np.int64(356), np.int64(357), np.int64(358), np.int64(359), np.int64(360), np.int64(361), np.int64(362)]
07 =
[np.int64(374), np.int64(375), np.int64(376), np.int64(377), np.int64(378), np.int64(379), np.int64(380), np.int64(381), np.int64(382), np.int64(383), np.int64(384), np.int64(385), np.int64(386), np.int64(387), np.int64(388), np.int64(389), np.int64(390), np.int64(391), np.int64(392)]
08 =
[np.int64(403), np.int64(404), np.int64(405), np.int64(406), np.int64(407), np.int64(408), np.int64(409), np.int64(410), np.int64(411), np.int64(412), np.int64(413)]
09 =
[np.int64(425), np.int64(426), np.int64(427), np.int64(428), np.int64(429), np.int64(430), np.int64(431), np.int64(432), np.int64(433), np.int64(434), np.int64(435), np.int64(436), np.int64(437), np.int64(438), np.int64(439), np.int64(440), np.int64(441), np.int64(442), np.int64(443)]
10 =
[np.int64(454), np.int64(455), np.int64(456), np.int64(457), np.int64(458), np.int64(459), np.int64(460), np.int64(461), np.int64(462), np.int64(463), np.int64(464)]
11 =
[np.int64(476), np.int64(477), np.int64(478), np.int64(479), np.int64(480), np.int64(481), np.int64(482), np.int64(483), np.int64(484), np.int64(485), np.int64(486), np.int64(487), np.int64(488), np.int64(489), np.int64(490), np.int64(491), np.int64(492), np.int64(493), np.int64(494)]
12 =
[np.int64(505), np.int64(506), np.int64(507), np.int64(508), np.int64(509), np.int64(510), np.int64(511), np.int64(512), np.int64(513), np.int64(514), np.int64(515), np.int64(517), np.int64(519), np.int64(520), np.int64(521), np.int64(522), np.int64(523)]
13 =
[np.int64(539), np.int64(541), np.int64(542), np.int64(543), np.int64(544)]
14 =
[np.int64(566), np.int64(567), np.int64(568), np.int64(569), np.int64(570), np.int64(571), np.int64(572), np.int64(573)]
15 =
[np.int64(577), np.int64(578), np.int64(579), np.int64(580), np.int64(581), np.int64(582), np.int64(583), np.int64(584)]
16 =
[np.int64(596), np.int64(597), np.int64(598), np.int64(599), np.int64(600), np.int64(601), np.int64(602), np.int64(603), np.int64(604), np.int64(605), np.int64(606), np.int64(607), np.int64(608), np.int64(609), np.int64(610), np.int64(611), np.int64(612), np.int64(613), np.int64(614)]
17 =
[np.int64(626), np.int64(627), np.int64(628), np.int64(629), np.int64(630), np.int64(631), np.int64(632), np.int64(633), np.int64(634)]
18 =
[np.int64(647), np.int64(648), np.int64(649), np.int64(650), np.int64(651), np.int64(652), np.int64(653), np.int64(654), np.int64(655), np.int64(656), np.int64(657), np.int64(658), np.int64(659), np.int64(660), np.int64(661), np.int64(662), np.int64(663), np.int64(664), np.int64(665), np.int64(666)]
19 =
[np.int64(670), np.int64(671)]
20 =
[np.int64(698), np.int64(699), np.int64(700), np.int64(701), np.int64(702), np.int64(703), np.int64(704), np.int64(705), np.int64(706), np.int64(707), np.int64(708), np.int64(709), np.int64(710), np.int64(711), np.int64(712), np.int64(713), np.int64(714), np.int64(715), np.int64(716)]
21 =
[np.int64(719), np.int64(720), np.int64(721), np.int64(722)]
len() =
22

content_top = 187, content_bottom = 720 = geom_data["content"]
content_bounds = geom_data["content_bounds"] = Bounds(left=0, top=719, right=724, bottom=722)
content_bounds.bottom === inner content panel bottom (line below bottom row of text) background is basically solid color below content bottom bounds (the noise)
content_bounds.top === bottom of the text of the text above the bottom row of text


# phone - mailbox - normalized (1218, 738)
clusters
00 =
[np.int64(190), np.int64(191), np.int64(192), np.int64(193), np.int64(194), np.int64(195), np.int64(196), np.int64(197)]
01 =
[np.int64(209), np.int64(210), np.int64(211), np.int64(212), np.int64(213), np.int64(214), np.int64(215), np.int64(216), np.int64(217), np.int64(218), np.int64(219), np.int64(220), np.int64(221), np.int64(222), np.int64(223), np.int64(224), np.int64(225), np.int64(226), np.int64(227), np.int64(228)]
02 =
[np.int64(238), np.int64(239), np.int64(240), np.int64(241), np.int64(242), np.int64(243), np.int64(244), np.int64(245), np.int64(246), np.int64(247), np.int64(248)]
03 =
[np.int64(261), np.int64(262), np.int64(263), np.int64(264), np.int64(265), np.int64(266), np.int64(267), np.int64(268), np.int64(269), np.int64(270), np.int64(271), np.int64(272), np.int64(273), np.int64(274), np.int64(275), np.int64(276), np.int64(277), np.int64(278)]
04 =
[np.int64(289), np.int64(290), np.int64(291), np.int64(292), np.int64(293), np.int64(294), np.int64(295), np.int64(296), np.int64(297), np.int64(298), np.int64(299)]
05 =
[np.int64(311), np.int64(312), np.int64(313), np.int64(314), np.int64(315), np.int64(316), np.int64(317), np.int64(318), np.int64(319), np.int64(320), np.int64(321), np.int64(322), np.int64(323), np.int64(324), np.int64(325), np.int64(326), np.int64(327), np.int64(328), np.int64(329)]
06 =
[np.int64(340), np.int64(341), np.int64(342), np.int64(343), np.int64(344), np.int64(345), np.int64(346), np.int64(347), np.int64(348), np.int64(349), np.int64(350)]
07 =
[np.int64(362), np.int64(363), np.int64(364), np.int64(365), np.int64(366), np.int64(367), np.int64(368), np.int64(369), np.int64(370), np.int64(371), np.int64(372), np.int64(373), np.int64(374), np.int64(375), np.int64(376), np.int64(377), np.int64(378), np.int64(379), np.int64(380)]
08 =
[np.int64(391), np.int64(392), np.int64(393), np.int64(394), np.int64(395), np.int64(396), np.int64(397), np.int64(398), np.int64(399), np.int64(400), np.int64(401)]
09 =
[np.int64(414), np.int64(415), np.int64(416), np.int64(417), np.int64(418), np.int64(419), np.int64(420), np.int64(421), np.int64(422), np.int64(423), np.int64(424), np.int64(425), np.int64(426), np.int64(427), np.int64(428), np.int64(429), np.int64(430), np.int64(431), np.int64(432)]
10 =
[np.int64(442), np.int64(443), np.int64(444), np.int64(445), np.int64(446), np.int64(447), np.int64(448), np.int64(449), np.int64(450), np.int64(451), np.int64(452)]
11 =
[np.int64(455), np.int64(456), np.int64(457), np.int64(458), np.int64(459), np.int64(460), np.int64(461), np.int64(462), np.int64(463), np.int64(464), np.int64(465), np.int64(466), np.int64(467), np.int64(468), np.int64(469), np.int64(471), np.int64(472), np.int64(474)]
12 =
[np.int64(477), np.int64(479), np.int64(480), np.int64(482)]
13 =
[np.int64(485), np.int64(487), np.int64(488), np.int64(490), np.int64(492), np.int64(493), np.int64(495), np.int64(496), np.int64(497), np.int64(498), np.int64(499), np.int64(500), np.int64(501), np.int64(503), np.int64(504), np.int64(505), np.int64(506), np.int64(507), np.int64(508), np.int64(509)]
14 =
[np.int64(514), np.int64(515), np.int64(516), np.int64(517), np.int64(518), np.int64(519), np.int64(520), np.int64(521)]
15 =
[np.int64(533), np.int64(534), np.int64(535), np.int64(536), np.int64(537), np.int64(538), np.int64(539), np.int64(540), np.int64(541), np.int64(542), np.int64(543), np.int64(544), np.int64(545), np.int64(546), np.int64(547), np.int64(548), np.int64(549), np.int64(550), np.int64(551)]
16 =
[np.int64(562), np.int64(563), np.int64(564), np.int64(565), np.int64(566), np.int64(567), np.int64(568), np.int64(569), np.int64(570), np.int64(571), np.int64(572)]
17 =
[np.int64(584), np.int64(585), np.int64(586), np.int64(587), np.int64(588), np.int64(589), np.int64(590), np.int64(591), np.int64(592), np.int64(593), np.int64(594), np.int64(595), np.int64(596), np.int64(597), np.int64(598), np.int64(599), np.int64(600), np.int64(601), np.int64(602)]
18 =
[np.int64(613), np.int64(614), np.int64(615), np.int64(616), np.int64(617), np.int64(618), np.int64(619), np.int64(620), np.int64(621), np.int64(622), np.int64(623)]
19 =
[np.int64(635), np.int64(636), np.int64(637), np.int64(638), np.int64(639), np.int64(640), np.int64(641), np.int64(642), np.int64(643), np.int64(644), np.int64(645), np.int64(646), np.int64(647), np.int64(648), np.int64(649), np.int64(650), np.int64(651), np.int64(652), np.int64(653)]
20 =
[np.int64(686), np.int64(687), np.int64(688), np.int64(689), np.int64(690), np.int64(691), np.int64(692), np.int64(693), np.int64(694), np.int64(695), np.int64(696), np.int64(697), np.int64(698), np.int64(699), np.int64(700), np.int64(701), np.int64(702), np.int64(703), np.int64(704)]
21 =
[np.int64(717), np.int64(718), np.int64(719), np.int64(720), np.int64(721), np.int64(722), np.int64(723)]
len() =
22

filtered
00 =
[np.int64(190), np.int64(191), np.int64(192), np.int64(193), np.int64(194), np.int64(195), np.int64(196), np.int64(197)]
01 =
[np.int64(209), np.int64(210), np.int64(211), np.int64(212), np.int64(213), np.int64(214), np.int64(215), np.int64(216), np.int64(217), np.int64(218), np.int64(219), np.int64(220), np.int64(221), np.int64(222), np.int64(223), np.int64(224), np.int64(225), np.int64(226), np.int64(227), np.int64(228)]
02 =
[np.int64(238), np.int64(239), np.int64(240), np.int64(241), np.int64(242), np.int64(243), np.int64(244), np.int64(245), np.int64(246), np.int64(247), np.int64(248)]
03 =
[np.int64(261), np.int64(262), np.int64(263), np.int64(264), np.int64(265), np.int64(266), np.int64(267), np.int64(268), np.int64(269), np.int64(270), np.int64(271), np.int64(272), np.int64(273), np.int64(274), np.int64(275), np.int64(276), np.int64(277), np.int64(278)]
04 =
[np.int64(289), np.int64(290), np.int64(291), np.int64(292), np.int64(293), np.int64(294), np.int64(295), np.int64(296), np.int64(297), np.int64(298), np.int64(299)]
05 =
[np.int64(311), np.int64(312), np.int64(313), np.int64(314), np.int64(315), np.int64(316), np.int64(317), np.int64(318), np.int64(319), np.int64(320), np.int64(321), np.int64(322), np.int64(323), np.int64(324), np.int64(325), np.int64(326), np.int64(327), np.int64(328), np.int64(329)]
06 =
[np.int64(340), np.int64(341), np.int64(342), np.int64(343), np.int64(344), np.int64(345), np.int64(346), np.int64(347), np.int64(348), np.int64(349), np.int64(350)]
07 =
[np.int64(362), np.int64(363), np.int64(364), np.int64(365), np.int64(366), np.int64(367), np.int64(368), np.int64(369), np.int64(370), np.int64(371), np.int64(372), np.int64(373), np.int64(374), np.int64(375), np.int64(376), np.int64(377), np.int64(378), np.int64(379), np.int64(380)]
08 =
[np.int64(391), np.int64(392), np.int64(393), np.int64(394), np.int64(395), np.int64(396), np.int64(397), np.int64(398), np.int64(399), np.int64(400), np.int64(401)]
09 =
[np.int64(414), np.int64(415), np.int64(416), np.int64(417), np.int64(418), np.int64(419), np.int64(420), np.int64(421), np.int64(422), np.int64(423), np.int64(424), np.int64(425), np.int64(426), np.int64(427), np.int64(428), np.int64(429), np.int64(430), np.int64(431), np.int64(432)]
10 =
[np.int64(442), np.int64(443), np.int64(444), np.int64(445), np.int64(446), np.int64(447), np.int64(448), np.int64(449), np.int64(450), np.int64(451), np.int64(452)]
11 =
[np.int64(455), np.int64(456), np.int64(457), np.int64(458), np.int64(459), np.int64(460), np.int64(461), np.int64(462), np.int64(463), np.int64(464), np.int64(465), np.int64(466), np.int64(467), np.int64(468), np.int64(469), np.int64(471), np.int64(472), np.int64(474)]
12 =
[np.int64(477), np.int64(479), np.int64(480), np.int64(482)]
13 =
[np.int64(485), np.int64(487), np.int64(488), np.int64(490), np.int64(492), np.int64(493), np.int64(495), np.int64(496), np.int64(497), np.int64(498), np.int64(499), np.int64(500), np.int64(501), np.int64(503), np.int64(504), np.int64(505), np.int64(506), np.int64(507), np.int64(508), np.int64(509)]
14 =
[np.int64(514), np.int64(515), np.int64(516), np.int64(517), np.int64(518), np.int64(519), np.int64(520), np.int64(521)]
15 =
[np.int64(533), np.int64(534), np.int64(535), np.int64(536), np.int64(537), np.int64(538), np.int64(539), np.int64(540), np.int64(541), np.int64(542), np.int64(543), np.int64(544), np.int64(545), np.int64(546), np.int64(547), np.int64(548), np.int64(549), np.int64(550), np.int64(551)]
16 =
[np.int64(562), np.int64(563), np.int64(564), np.int64(565), np.int64(566), np.int64(567), np.int64(568), np.int64(569), np.int64(570), np.int64(571), np.int64(572)]
17 =
[np.int64(584), np.int64(585), np.int64(586), np.int64(587), np.int64(588), np.int64(589), np.int64(590), np.int64(591), np.int64(592), np.int64(593), np.int64(594), np.int64(595), np.int64(596), np.int64(597), np.int64(598), np.int64(599), np.int64(600), np.int64(601), np.int64(602)]
18 =
[np.int64(613), np.int64(614), np.int64(615), np.int64(616), np.int64(617), np.int64(618), np.int64(619), np.int64(620), np.int64(621), np.int64(622), np.int64(623)]
19 =
[np.int64(635), np.int64(636), np.int64(637), np.int64(638), np.int64(639), np.int64(640), np.int64(641), np.int64(642), np.int64(643), np.int64(644), np.int64(645), np.int64(646), np.int64(647), np.int64(648), np.int64(649), np.int64(650), np.int64(651), np.int64(652), np.int64(653)]
20 =
[np.int64(686), np.int64(687), np.int64(688), np.int64(689), np.int64(690), np.int64(691), np.int64(692), np.int64(693), np.int64(694), np.int64(695), np.int64(696), np.int64(697), np.int64(698), np.int64(699), np.int64(700), np.int64(701), np.int64(702), np.int64(703), np.int64(704)]
21 =
[np.int64(717), np.int64(718), np.int64(719), np.int64(720), np.int64(721), np.int64(722), np.int64(723)]
len() =
22

content_top = 193, content_bottom = 720 = geom_data["content"]
content_bounds = geom_data["content_bounds"] = Bounds(left=0, top=717, right=737, bottom=723)
ok so this picked up something before bottom of container, as bottom of container. the background noise is light and multi coloured 
content_bounds.bottom === bottom of panel/container. 
content_bounds.top === bottom of the inner content panel, below the last line of text


# tablet - normalized (1218, 716)
clusters
00 =
[np.int64(183), np.int64(184), np.int64(185), np.int64(186), np.int64(187), np.int64(188), np.int64(189), np.int64(190)]
01 =
[np.int64(241), np.int64(242), np.int64(243), np.int64(244), np.int64(245), np.int64(246), np.int64(247), np.int64(248), np.int64(249)]
02 =
[np.int64(252), np.int64(253), np.int64(254), np.int64(255), np.int64(256), np.int64(257), np.int64(258), np.int64(259)]
03 =
[np.int64(271), np.int64(272), np.int64(273), np.int64(274), np.int64(275), np.int64(276), np.int64(277), np.int64(278), np.int64(279), np.int64(280), np.int64(281), np.int64(282), np.int64(283), np.int64(284), np.int64(285), np.int64(286), np.int64(287), np.int64(288), np.int64(289)]
04 =
[np.int64(300), np.int64(301), np.int64(302), np.int64(303), np.int64(304), np.int64(305), np.int64(306), np.int64(307), np.int64(308), np.int64(309), np.int64(310)]
05 =
[np.int64(320), np.int64(321), np.int64(322), np.int64(323), np.int64(324), np.int64(325), np.int64(326), np.int64(327), np.int64(328), np.int64(329), np.int64(330), np.int64(331), np.int64(332), np.int64(333), np.int64(334), np.int64(335), np.int64(336), np.int64(337), np.int64(338), np.int64(339), np.int64(340)]
06 =
[np.int64(351), np.int64(352), np.int64(353), np.int64(354), np.int64(355), np.int64(356), np.int64(357), np.int64(358), np.int64(359), np.int64(360), np.int64(361)]
07 =
[np.int64(373), np.int64(374), np.int64(375), np.int64(376), np.int64(377), np.int64(378), np.int64(379), np.int64(380), np.int64(381), np.int64(382), np.int64(383), np.int64(384), np.int64(385), np.int64(386), np.int64(387), np.int64(388), np.int64(389), np.int64(390), np.int64(391)]
08 =
[np.int64(402), np.int64(403), np.int64(404), np.int64(405), np.int64(406), np.int64(407), np.int64(408), np.int64(409), np.int64(410), np.int64(411), np.int64(412)]
09 =
[np.int64(423), np.int64(424), np.int64(425), np.int64(426), np.int64(427), np.int64(428), np.int64(429), np.int64(430), np.int64(431), np.int64(432), np.int64(433), np.int64(434), np.int64(435), np.int64(436), np.int64(437), np.int64(438), np.int64(439), np.int64(440), np.int64(441), np.int64(442)]
10 =
[np.int64(454), np.int64(455), np.int64(456), np.int64(457), np.int64(458), np.int64(459), np.int64(460), np.int64(461), np.int64(462), np.int64(463)]
11 =
[np.int64(475), np.int64(476), np.int64(477), np.int64(478), np.int64(479), np.int64(480), np.int64(481), np.int64(482), np.int64(483), np.int64(484), np.int64(485), np.int64(486), np.int64(487), np.int64(488), np.int64(489), np.int64(490), np.int64(491), np.int64(492), np.int64(493)]
12 =
[np.int64(505), np.int64(506), np.int64(507), np.int64(508), np.int64(509), np.int64(510), np.int64(511), np.int64(512), np.int64(513)]
13 =
[np.int64(566), np.int64(567), np.int64(568), np.int64(569), np.int64(570), np.int64(571), np.int64(572)]
14 =
[np.int64(577), np.int64(578), np.int64(579), np.int64(580), np.int64(581), np.int64(582), np.int64(583)]
15 =
[np.int64(594), np.int64(595), np.int64(596), np.int64(597), np.int64(598), np.int64(599), np.int64(600), np.int64(601), np.int64(602), np.int64(603), np.int64(604), np.int64(605), np.int64(606), np.int64(607), np.int64(608), np.int64(609), np.int64(610), np.int64(611), np.int64(612), np.int64(613)]
16 =
[np.int64(628), np.int64(629), np.int64(630), np.int64(631)]
17 =
[np.int64(646), np.int64(647), np.int64(648), np.int64(649), np.int64(650), np.int64(651), np.int64(652), np.int64(653), np.int64(654), np.int64(655), np.int64(656), np.int64(657), np.int64(658), np.int64(659), np.int64(660), np.int64(661), np.int64(662), np.int64(663), np.int64(664)]
18 =
[np.int64(698), np.int64(699), np.int64(700), np.int64(701), np.int64(702), np.int64(703), np.int64(704), np.int64(705), np.int64(706), np.int64(707), np.int64(708), np.int64(709), np.int64(710), np.int64(711), np.int64(712), np.int64(713), np.int64(714)]
len() =
19

filtered
00 =
[np.int64(183), np.int64(184), np.int64(185), np.int64(186), np.int64(187), np.int64(188), np.int64(189), np.int64(190)]
01 =
[np.int64(241), np.int64(242), np.int64(243), np.int64(244), np.int64(245), np.int64(246), np.int64(247), np.int64(248), np.int64(249)]
02 =
[np.int64(252), np.int64(253), np.int64(254), np.int64(255), np.int64(256), np.int64(257), np.int64(258), np.int64(259)]
03 =
[np.int64(271), np.int64(272), np.int64(273), np.int64(274), np.int64(275), np.int64(276), np.int64(277), np.int64(278), np.int64(279), np.int64(280), np.int64(281), np.int64(282), np.int64(283), np.int64(284), np.int64(285), np.int64(286), np.int64(287), np.int64(288), np.int64(289)]
04 =
[np.int64(300), np.int64(301), np.int64(302), np.int64(303), np.int64(304), np.int64(305), np.int64(306), np.int64(307), np.int64(308), np.int64(309), np.int64(310)]
05 =
[np.int64(320), np.int64(321), np.int64(322), np.int64(323), np.int64(324), np.int64(325), np.int64(326), np.int64(327), np.int64(328), np.int64(329), np.int64(330), np.int64(331), np.int64(332), np.int64(333), np.int64(334), np.int64(335), np.int64(336), np.int64(337), np.int64(338), np.int64(339), np.int64(340)]
06 =
[np.int64(351), np.int64(352), np.int64(353), np.int64(354), np.int64(355), np.int64(356), np.int64(357), np.int64(358), np.int64(359), np.int64(360), np.int64(361)]
07 =
[np.int64(373), np.int64(374), np.int64(375), np.int64(376), np.int64(377), np.int64(378), np.int64(379), np.int64(380), np.int64(381), np.int64(382), np.int64(383), np.int64(384), np.int64(385), np.int64(386), np.int64(387), np.int64(388), np.int64(389), np.int64(390), np.int64(391)]
08 =
[np.int64(402), np.int64(403), np.int64(404), np.int64(405), np.int64(406), np.int64(407), np.int64(408), np.int64(409), np.int64(410), np.int64(411), np.int64(412)]
09 =
[np.int64(423), np.int64(424), np.int64(425), np.int64(426), np.int64(427), np.int64(428), np.int64(429), np.int64(430), np.int64(431), np.int64(432), np.int64(433), np.int64(434), np.int64(435), np.int64(436), np.int64(437), np.int64(438), np.int64(439), np.int64(440), np.int64(441), np.int64(442)]
10 =
[np.int64(454), np.int64(455), np.int64(456), np.int64(457), np.int64(458), np.int64(459), np.int64(460), np.int64(461), np.int64(462), np.int64(463)]
11 =
[np.int64(475), np.int64(476), np.int64(477), np.int64(478), np.int64(479), np.int64(480), np.int64(481), np.int64(482), np.int64(483), np.int64(484), np.int64(485), np.int64(486), np.int64(487), np.int64(488), np.int64(489), np.int64(490), np.int64(491), np.int64(492), np.int64(493)]
12 =
[np.int64(505), np.int64(506), np.int64(507), np.int64(508), np.int64(509), np.int64(510), np.int64(511), np.int64(512), np.int64(513)]
13 =
[np.int64(566), np.int64(567), np.int64(568), np.int64(569), np.int64(570), np.int64(571), np.int64(572)]
14 =
[np.int64(577), np.int64(578), np.int64(579), np.int64(580), np.int64(581), np.int64(582), np.int64(583)]
15 =
[np.int64(594), np.int64(595), np.int64(596), np.int64(597), np.int64(598), np.int64(599), np.int64(600), np.int64(601), np.int64(602), np.int64(603), np.int64(604), np.int64(605), np.int64(606), np.int64(607), np.int64(608), np.int64(609), np.int64(610), np.int64(611), np.int64(612), np.int64(613)]
16 =
[np.int64(628), np.int64(629), np.int64(630), np.int64(631)]
17 =
[np.int64(646), np.int64(647), np.int64(648), np.int64(649), np.int64(650), np.int64(651), np.int64(652), np.int64(653), np.int64(654), np.int64(655), np.int64(656), np.int64(657), np.int64(658), np.int64(659), np.int64(660), np.int64(661), np.int64(662), np.int64(663), np.int64(664)]
18 =
[np.int64(698), np.int64(699), np.int64(700), np.int64(701), np.int64(702), np.int64(703), np.int64(704), np.int64(705), np.int64(706), np.int64(707), np.int64(708), np.int64(709), np.int64(710), np.int64(711), np.int64(712), np.int64(713), np.int64(714)]
len() =
19

content_top = 186, content_bottom = 706 = geom_data["content"]
content_bounds = geom_data["content_bounds"] = Bounds(left=0, top=698, right=715, bottom=714)
ok so this completely missed the bottom of the container, content panel and inner content panel. It latched onto bottom of bottom row text as container bottom,
. the background noise mostly dark, some color 1/6th of left side. the bottom of container edges more or less none excistant I can barely make them out 
content_bounds.bottom === bottom of bottom text, 2px short of container bottom, same edges. 
content_bounds.top === bottom of the text above the bottom row of text
content_bottom slices through the middle of the bottom line of text


so the only consistent bottom edges are bottom row text, we don't really care about actual bottom container/panels as long as we capture what ever is bottom of screen

content_bounds = geom_data["content_bounds"] = Bounds(left=0, top=719, right=724, bottom=722)
content_bounds = geom_data["content_bounds"] = Bounds(left=0, top=717, right=737, bottom=723)
content_bounds = geom_data["content_bounds"] = Bounds(left=0, top=698, right=715, bottom=714)



tab_row
00 =
[np.int64(123), np.int64(124), np.int64(125), np.int64(126), np.int64(127), np.int64(128), np.int64(129), np.int64(130)]
01 =
[np.int64(168), np.int64(169), np.int64(170), np.int64(171), np.int64(172), np.int64(173), np.int64(174), np.int64(175)]
02 =
[np.int64(191), np.int64(192), np.int64(193), np.int64(194), np.int64(195), np.int64(196)]
03 =
[np.int64(211), np.int64(212), np.int64(213), np.int64(214), np.int64(215), np.int64(216), np.int64(217), np.int64(218), np.int64(219), np.int64(220), np.int64(221), np.int64(222), np.int64(223), np.int64(224), np.int64(225), np.int64(226)]
04 =
[np.int64(262), np.int64(263), np.int64(264), np.int64(265), np.int64(266), np.int64(267), np.int64(268), np.int64(269), np.int64(270), np.int64(271), np.int64(272), np.int64(273), np.int64(274), np.int64(275), np.int64(276), np.int64(277)]
05 =
[np.int64(290), np.int64(291), np.int64(292), np.int64(293), np.int64(294), np.int64(295), np.int64(296), np.int64(297), np.int64(298), np.int64(299)]
06 =
[np.int64(313), np.int64(314), np.int64(315), np.int64(316), np.int64(317), np.int64(318), np.int64(319), np.int64(320), np.int64(321), np.int64(322), np.int64(323), np.int64(324), np.int64(325), np.int64(326), np.int64(327), np.int64(328)]
07 =
[np.int64(341), np.int64(342), np.int64(343), np.int64(344), np.int64(345), np.int64(346), np.int64(347), np.int64(348), np.int64(349)]
08 =
[np.int64(364), np.int64(365), np.int64(366), np.int64(367), np.int64(368), np.int64(369), np.int64(370), np.int64(371), np.int64(372), np.int64(373), np.int64(374), np.int64(375), np.int64(376), np.int64(377), np.int64(378), np.int64(379)]
09 =
[np.int64(392), np.int64(393), np.int64(394), np.int64(395), np.int64(396), np.int64(397), np.int64(398), np.int64(399), np.int64(400)]
10 =
[np.int64(415), np.int64(416), np.int64(417), np.int64(418), np.int64(419), np.int64(420), np.int64(421), np.int64(422), np.int64(423), np.int64(424), np.int64(425), np.int64(426), np.int64(427), np.int64(428), np.int64(429), np.int64(430)]
11 =
[np.int64(443), np.int64(444), np.int64(445), np.int64(446), np.int64(447), np.int64(448), np.int64(449)]
12 =
[np.int64(534), np.int64(535), np.int64(536), np.int64(537), np.int64(538), np.int64(539), np.int64(540), np.int64(541), np.int64(542), np.int64(543), np.int64(544), np.int64(545), np.int64(546), np.int64(547), np.int64(548), np.int64(549)]
13 =
[np.int64(585), np.int64(586), np.int64(587), np.int64(588), np.int64(589), np.int64(590), np.int64(591), np.int64(592), np.int64(593), np.int64(594), np.int64(595), np.int64(596), np.int64(597), np.int64(598), np.int64(599), np.int64(600)]
14 =
[np.int64(636), np.int64(637), np.int64(638), np.int64(639), np.int64(640), np.int64(641), np.int64(642), np.int64(643), np.int64(644), np.int64(645), np.int64(646), np.int64(647), np.int64(648), np.int64(649), np.int64(650), np.int64(651)]
15 =
[np.int64(688), np.int64(689), np.int64(690), np.int64(691), np.int64(692), np.int64(693), np.int64(694), np.int64(695), np.int64(696), np.int64(697), np.int64(698), np.int64(699), np.int64(700), np.int64(701), np.int64(702)]
len() =
16

selected
0 =
[np.int64(123), np.int64(124), np.int64(125), np.int64(126), np.int64(127), np.int64(128), np.int64(129), np.int64(130)]
1 =
[np.int64(168), np.int64(169), np.int64(170), np.int64(171), np.int64(172), np.int64(173), np.int64(174), np.int64(175)]
len() =
2


t1
Bounds(left=0, top=np.int64(123), right=737, bottom=np.int64(130))
t2
Bounds(left=0, top=np.int64(168), right=737, bottom=np.int64(175))