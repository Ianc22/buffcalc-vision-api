# test_extract_header.py

# from header_service import extract_header
# from table_service import extract_table, extract_battle_stats

# -----------------------------------------
# Paste your OCR rows here for quick testing
# -----------------------------------------

# from visions.header_service import extract_header


# rows =   [
#         {
#                 "y": 54.75,
#                 "blocks": [
#                         {
#                                 "text": "￥#076",
#                                 "confidence": 0.8160734176635742,
#                                 "center_x": 189.0,
#                                 "center_y": 54.75
#                         }
#                 ]
#         },
#         {
#                 "y": 89.75,
#                 "blocks": [
#                         {
#                                 "text": "ITSLTashen",
#                                 "confidence": 0.9379116296768188,
#                                 "center_x": 215.5,
#                                 "center_y": 90.0
#                         },
#                         {
#                                 "text": "LV.35CommonTribe",
#                                 "confidence": 0.9633356332778931,
#                                 "center_x": 795.5,
#                                 "center_y": 89.5
#                         }
#                 ]
#         },
#         {
#                 "y": 132.625,
#                 "blocks": [
#                         {
#                                 "text": "-17.406",
#                                 "confidence": 0.9588032364845276,
#                                 "center_x": 231.5,
#                                 "center_y": 132.0
#                         },
#                         {
#                                 "text": "1:10+",
#                                 "confidence": 0.9756594896316528,
#                                 "center_x": 525.5,
#                                 "center_y": 135.5
#                         },
#                         {
#                                 "text": "C000°096",
#                                 "confidence": 0.8410818576812744,
#                                 "center_x": 835.5,
#                                 "center_y": 131.5
#                         }
#                 ]
#         },
#         {
#                 "y": 158.3125,
#                 "blocks": [
#                         {
#                                 "text": "259.816)",
#                                 "confidence": 0.8716663122177124,
#                                 "center_x": 83.5,
#                                 "center_y": 156.0
#                         },
#                         {
#                                 "text": "Casualty Ratio",
#                                 "confidence": 0.9446930289268494,
#                                 "center_x": 526.0,
#                                 "center_y": 165.25
#                         },
#                         {
#                                 "text": "261826)",
#                                 "confidence": 0.9678876996040344,
#                                 "center_x": 973.5,
#                                 "center_y": 156.0
#                         }
#                 ]
#         },
#         {
#                 "y": 233.8125,
#                 "blocks": [
#                         {
#                                 "text": "PersianImmortal",
#                                 "confidence": 0.9248817563056946,
#                                 "center_x": 212.0,
#                                 "center_y": 235.5
#                         },
#                         {
#                                 "text": "133100",
#                                 "confidence": 0.9971950650215149,
#                                 "center_x": 457.0,
#                                 "center_y": 233.5
#                         },
#                         {
#                                 "text": "VII Champion Pikemen",
#                                 "confidence": 0.9631943702697754,
#                                 "center_x": 725.0,
#                                 "center_y": 233.75
#                         },
#                         {
#                                 "text": "160.000",
#                                 "confidence": 0.9845430254936218,
#                                 "center_x": 970.5,
#                                 "center_y": 233.5
#                         }
#                 ]
#         },
#         {
#                 "y": 323.75,
#                 "blocks": [
#                         {
#                                 "text": "Losses",
#                                 "confidence": 0.9950849413871765,
#                                 "center_x": 119.5,
#                                 "center_y": 324.0
#                         },
#                         {
#                                 "text": "160.000",
#                                 "confidence": 0.9178539514541626,
#                                 "center_x": 969.5,
#                                 "center_y": 323.5
#                         }
#                 ]
#         },
#         {
#                 "y": 379.375,
#                 "blocks": [
#                         {
#                                 "text": "Gravely Wounded",
#                                 "confidence": 0.9583147168159485,
#                                 "center_x": 172.5,
#                                 "center_y": 379.0
#                         },
#                         {
#                                 "text": "580",
#                                 "confidence": 0.9967846870422363,
#                                 "center_x": 481.0,
#                                 "center_y": 380.5
#                         },
#                         {
#                                 "text": "Gravely Wounded",
#                                 "confidence": 0.9913274049758911,
#                                 "center_x": 692.5,
#                                 "center_y": 379.0
#                         }
#                 ]
#         },
#         {
#                 "y": 433.625,
#                 "blocks": [
#                         {
#                                 "text": "M Lightly Wounded",
#                                 "confidence": 0.9183419346809387,
#                                 "center_x": 148.0,
#                                 "center_y": 432.5
#                         },
#                         {
#                                 "text": "2.321",
#                                 "confidence": 0.9375272989273071,
#                                 "center_x": 470.0,
#                                 "center_y": 435.0
#                         },
#                         {
#                                 "text": "M Lightly Wounded",
#                                 "confidence": 0.9089417457580566,
#                                 "center_x": 670.0,
#                                 "center_y": 433.5
#                         }
#                 ]
#         },
#         {
#                 "y": 489.5,
#                 "blocks": [
#                         {
#                                 "text": "Remaining",
#                                 "confidence": 0.9964365363121033,
#                                 "center_x": 137.25,
#                                 "center_y": 489.5
#                         },
#                         {
#                                 "text": "130,199",
#                                 "confidence": 0.9637232422828674,
#                                 "center_x": 458.5,
#                                 "center_y": 489.5
#                         },
#                         {
#                                 "text": "Remaining",
#                                 "confidence": 0.9960787892341614,
#                                 "center_x": 661.25,
#                                 "center_y": 489.5
#                         }
#                 ]
#         },
#         {
#                 "y": 568.5,
#                 "blocks": [
#                         {
#                                 "text": "REWARDS",
#                                 "confidence": 0.9861599802970886,
#                                 "center_x": 113.0,
#                                 "center_y": 568.5
#                         }
#                 ]
#         }
# ]

# # -----------------------------------------
# # Run the header extractor
# # -----------------------------------------

# header = extract_header(rows)

# print("\n=== Parsed Header ===\n")
# for k, v in header.items():
#     print(f"{k}: {v}")

# from visions.header_service import extract_header
# from visions.pipeline.summary_pipeline import merge_header_blocks


# def extract_entity_header(rows):
#     return extract_header(merge_header_blocks(rows))


 # -----------------------------------------
        # 3) Parse headers
        # -----------------------------------------
# from visions.pipeline.summary_pipeline import extract_casualty_ratio, extract_entity_header

# player_header = extract_entity_header(player_rows)
# enemy_header  = extract_entity_header(enemy_rows)


# # -----------------------------------------
# # 4) Extract casualty ratio from full OCR
# # -----------------------------------------
# ratio = extract_casualty_ratio(right_blocks)


# -----------------------------------------
# Local test harness for header + ratio parsing
# -----------------------------------------
import re

from visions.header_service import extract_header


def extract_casualty_ratio(blocks):
    for _, (text, _) in blocks:
        if not text:
            continue
        m = re.search(r"\b\d+:\d+\+?\b", text)
        if m:
            return m.group(0)
    return None

def extract_entity_header(rows):
    return extract_header(merge_header_blocks(rows))

def merge_header_blocks(blocks):
    return [{"blocks": blocks}]

# Example payload returned by your deploy
test_payload = {
    "player_rows": [
        # Example OCR blocks for player header
        # Replace these with your real logs
        {"text": "#076", "center_x": 100, "center_y": 40},
        {"text": "TSL]Tashen", "center_x": 200, "center_y": 40},
    ],
    "enemy_rows": [
        {"text": "Lv.35CommonTribe", "center_x": 150, "center_y": 60},
        {"text": "960.000", "center_x": 250, "center_y": 60},
    ],
    "right_blocks": [
        # PaddleOCR-style blocks: (quad, (text, conf))
        (
            [[10, 10], [200, 10], [200, 40], [10, 40]],
            ("Lv.35CommonTribe", 0.95)
        ),
        (
            [[10, 50], [200, 50], [200, 80], [10, 80]],
            ("960.000", 0.93)
        ),
        (
            [[10, 90], [200, 90], [200, 120], [10, 120]],
            ("1:10+", 0.99)
        ),
    ]
}
import json

# Paste your JSON payload here
payload_json = r'''
{"player_rows":[{"text":"##076","confidence":0.807337760925293,"center_x":174.0,"center_y":34.0,"bbox":[141.0,25.0,207.0,43.0],"quad":[[141.0,25.0],[207.0,25.0],[207.0,43.0],[141.0,43.0]]},{"text":"ITSL]Tashen","confidence":0.8576123714447021,"center_x":199.0,"center_y":67.5,"bbox":[134.0,55.0,264.0,80.0],"quad":[[134.0,55.0],[264.0,55.0],[264.0,80.0],[134.0,80.0]]}],"enemy_rows":[{"text":"Lv.35CommonTribe","confidence":0.9580173492431641,"center_x":200.5,"center_y":65.75,"bbox":[96.0,54.0,305.0,78.0],"quad":[[96.0,54.0],[305.0,55.0],[305.0,78.0],[96.0,76.0]]},{"text":"960.000","confidence":0.9351419806480408,"center_x":220.5,"center_y":108.0,"bbox":[171.0,97.0,270.0,119.0],"quad":[[171.0,97.0],[270.0,97.0],[270.0,119.0],[171.0,119.0]]}],"right_blocks":[{"text":"*#076","confidence":0.8197572827339172,"center_x":175.5,"center_y":33.5,"bbox":[141.0,23.0,210.0,44.0],"quad":[[141.0,23.0],[210.0,23.0],[210.0,44.0],[141.0,44.0]]},{"text":"ITSL]Tashen","confidence":0.8792415261268616,"center_x":199.5,"center_y":68.0,"bbox":[134.0,55.0,265.0,81.0],"quad":[[134.0,55.0],[265.0,55.0],[265.0,81.0],[134.0,81.0]]},{"text":"Lv.35CommonTribe","confidence":0.9765174388885498,"center_x":781.5,"center_y":66.0,"bbox":[676.0,54.0,887.0,78.0],"quad":[[676.0,54.0],[887.0,54.0],[887.0,78.0],[676.0,78.0]]},{"text":"-17.406","confidence":0.9721564054489136,"center_x":210.5,"center_y":109.0,"bbox":[160.0,98.0,261.0,120.0],"quad":[[160.0,98.0],[261.0,98.0],[261.0,120.0],[160.0,120.0]]},{"text":"C 000096","confidence":0.8757983446121216,"center_x":820.0,"center_y":107.5,"bbox":[751.0,93.0,889.0,122.0],"quad":[[751.0,93.0],[889.0,93.0],[889.0,122.0],[751.0,122.0]]},{"text":"1:10+","confidence":0.9546386003494263,"center_x":512.5,"center_y":114.0,"bbox":[481.0,103.0,544.0,125.0],"quad":[[481.0,103.0],[544.0,103.0],[544.0,125.0],[481.0,125.0]]},{"text":"(259.816)","confidence":0.8090355396270752,"center_x":67.0,"center_y":131.5,"bbox":[26.0,121.0,108.0,142.0],"quad":[[26.0,121.0],[108.0,121.0],[108.0,142.0],[26.0,142.0]]},{"text":"(261826)","confidence":0.9035197496414185,"center_x":959.0,"center_y":132.0,"bbox":[918.0,121.0,1000.0,143.0],"quad":[[918.0,121.0],[1000.0,121.0],[1000.0,143.0],[918.0,143.0]]},{"text":"Casualty Ratio","confidence":0.9826075434684753,"center_x":510.5,"center_y":141.5,"bbox":[441.0,130.0,580.0,153.0],"quad":[[441.0,131.0],[580.0,130.0],[580.0,152.0],[441.0,153.0]]},{"text":"S VII Persian Immortal","confidence":0.930453360080719,"center_x":155.75,"center_y":210.75,"bbox":[26.0,193.0,285.0,228.0],"quad":[[27.0,193.0],[285.0,199.0],[285.0,228.0],[26.0,223.0]]},{"text":"133,100","confidence":0.936494767665863,"center_x":443.0,"center_y":211.0,"bbox":[401.0,198.0,485.0,224.0],"quad":[[401.0,198.0],[485.0,198.0],[485.0,224.0],[401.0,224.0]]},{"text":"VII Champion Pikemen","confidence":0.9784632921218872,"center_x":708.5,"center_y":209.5,"bbox":[584.0,195.0,833.0,224.0],"quad":[[584.0,195.0],[833.0,197.0],[833.0,224.0],[584.0,222.0]]},{"text":"160.000","confidence":0.9813790321350098,"center_x":955.5,"center_y":211.0,"bbox":[915.0,200.0,996.0,222.0],"quad":[[915.0,200.0],[996.0,200.0],[996.0,222.0],[915.0,222.0]]},{"text":"Losses","confidence":0.9943055510520935,"center_x":104.5,"center_y":301.0,"bbox":[70.0,289.0,139.0,313.0],"quad":[[71.0,289.0],[139.0,292.0],[138.0,313.0],[70.0,310.0]]},{"text":"88","confidence":0.542639970779419,"center_x":562.75,"center_y":301.75,"bbox":[546.0,285.0,580.0,318.0],"quad":[[562.0,285.0],[580.0,300.0],[563.0,318.0],[546.0,304.0]]},{"text":"Losses","confidence":0.9949547648429871,"center_x":625.5,"center_y":301.5,"bbox":[590.0,289.0,661.0,314.0],"quad":[[591.0,289.0],[661.0,292.0],[660.0,314.0],[590.0,311.0]]},{"text":"160.000","confidence":0.9793807864189148,"center_x":956.0,"center_y":300.0,"bbox":[917.0,289.0,995.0,311.0],"quad":[[917.0,289.0],[995.0,289.0],[995.0,311.0],[917.0,311.0]]},{"text":"Gravely Wounded","confidence":0.9908062219619751,"center_x":159.0,"center_y":355.5,"bbox":[68.0,345.0,250.0,366.0],"quad":[[68.0,345.0],[250.0,345.0],[250.0,366.0],[68.0,366.0]]},{"text":"580","confidence":0.9977011680603027,"center_x":465.0,"center_y":356.5,"bbox":[446.0,344.0,484.0,369.0],"quad":[[446.0,344.0],[484.0,344.0],[484.0,369.0],[446.0,369.0]]},{"text":"Gravely Wounded","confidence":0.9931243062019348,"center_x":677.0,"center_y":355.0,"bbox":[580.0,343.0,774.0,367.0],"quad":[[580.0,343.0],[774.0,343.0],[774.0,367.0],[580.0,367.0]]},{"text":"0","confidence":0.7572844624519348,"center_x":989.0,"center_y":355.0,"bbox":[982.0,349.0,996.0,361.0],"quad":[[982.0,349.0],[996.0,349.0],[996.0,361.0],[982.0,361.0]]},{"text":"M Lightly Wounded","confidence":0.9238033294677734,"center_x":132.75,"center_y":410.25,"bbox":[23.0,397.0,243.0,424.0],"quad":[[23.0,397.0],[243.0,398.0],[242.0,424.0],[23.0,422.0]]},{"text":"2.321","confidence":0.9530587196350098,"center_x":454.5,"center_y":411.5,"bbox":[427.0,398.0,482.0,425.0],"quad":[[427.0,398.0],[482.0,398.0],[482.0,425.0],[427.0,425.0]]},{"text":"M Lightly Wounded","confidence":0.9379802942276001,"center_x":654.5,"center_y":410.25,"bbox":[545.0,397.0,764.0,424.0],"quad":[[545.0,397.0],[764.0,398.0],[764.0,424.0],[545.0,422.0]]},{"text":"0","confidence":0.8688449263572693,"center_x":989.0,"center_y":411.5,"bbox":[981.0,403.0,997.0,420.0],"quad":[[981.0,403.0],[997.0,403.0],[997.0,420.0],[981.0,420.0]]},{"text":"fe Remaining","confidence":0.83164381980896,"center_x":104.0,"center_y":465.0,"bbox":[25.0,448.0,183.0,482.0],"quad":[[25.0,448.0],[183.0,448.0],[183.0,482.0],[25.0,482.0]]},{"text":"130,199","confidence":0.9008477330207825,"center_x":443.0,"center_y":466.0,"bbox":[402.0,453.0,484.0,479.0],"quad":[[402.0,453.0],[484.0,453.0],[484.0,479.0],[402.0,479.0]]},{"text":"Remaining","confidence":0.9954793453216553,"center_x":644.5,"center_y":466.0,"bbox":[585.0,452.0,704.0,480.0],"quad":[[586.0,452.0],[704.0,455.0],[703.0,480.0],[585.0,477.0]]},{"text":"0","confidence":0.8448629379272461,"center_x":988.5,"center_y":465.5,"bbox":[981.0,457.0,996.0,474.0],"quad":[[981.0,457.0],[996.0,457.0],[996.0,474.0],[981.0,474.0]]},{"text":"REWARDS","confidence":0.991129994392395,"center_x":99.5,"center_y":545.0,"bbox":[34.0,533.0,165.0,557.0],"quad":[[34.0,533.0],[165.0,533.0],[165.0,557.0],[34.0,557.0]]}],"debug":{"flag":true}}
'''

# Load it
data = json.loads(payload_json)

player_rows = data["player_rows"]
enemy_rows = data["enemy_rows"]
right_blocks = data["right_blocks"]

# -----------------------------------------
# 1) Parse headers
# -----------------------------------------
player_header = extract_entity_header(player_rows)
enemy_header  = extract_entity_header(enemy_rows)

print("\n=== PLAYER HEADER ===")
print(player_header)

print("\n=== ENEMY HEADER ===")
print(enemy_header)

# -----------------------------------------
# 2) Extract casualty ratio
# -----------------------------------------
ratio = extract_casualty_ratio(right_blocks)

print("\n=== CASUALTY RATIO ===")
print(ratio)
