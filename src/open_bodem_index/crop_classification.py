from __future__ import annotations

from .data import crop_record, soil_record
from .state_shared import matches_pattern
from .types import AgriculturalSoilTypeCode, BrpCropCode, NutrientCode, NutrientSoilGroupCode


def calc_cropclass(crop_code: BrpCropCode, soil_code: AgriculturalSoilTypeCode, nutrient: NutrientCode) -> str:
    crop_name = crop_record(crop_code).name.lower()
    soil = soil_record(soil_code)
    soil_code = soil.code
    soiltype_n = soil.soiltype_n
    assert isinstance(nutrient, NutrientCode)
    nat = r"bos|rand|griend|natuur|houtwal|onbeteeld|onbekend|struweel|oever|riet|rietzoom|wandel|wilg|brandn|cultuur|poel|bomenrij"
    bkw = r"bomen|peren|bloem|rozen|facelia|hop|lupine|kers|bramen|heesters|elzen|pruimen|zonne|conifer|kruid|vaste|heg|boom|wijn|bloemkwek|heesters|^appelen|buxus|bes"
    grs = r"grasland|raaigras|rietzwenkgras|veldbeemdgras"
    sms = r"mais|corncob|snijmai"
    if nutrient is NutrientCode.PHOSPHORUS:
        value: str | None = None
        if matches_pattern(crop_name, grs):
            value = "gras"
        if matches_pattern(crop_name, sms):
            value = "mais"
        if matches_pattern(
            crop_name,
            r"andijv|augurk|bleeksel|raap|paksoi|pastin|peterselie|selderij|^sla|snijbiet|spinaz|venkel|kroten|chinese kool",
        ):
            value = "class0"
        if matches_pattern(
            crop_name,
            r"aardappel|augurk|boon|erwt|bonen|knofl|koolrabi|knolselderij|peul|rammenas|spruitkool|uien|zaaiui",
        ):
            value = "class1"
        if matches_pattern(
            crop_name,
            r"suikerbiet|bieten, suiker|bieten, voeder|voederbiet|zaadbiet|vlas|karwij|raapsteel|radicchio|radijs",
        ):
            value = "class2"
        if matches_pattern(
            crop_name,
            r"bloembol|gladiool|krokus|amaryl|narcis|tulp|lelie|gerst|klaver|wikke|luzerne|cichorei|pastinaak",
        ):
            value = "class3"
        if matches_pattern(
            crop_name,
            r"granen|hennep|haver|sorghum|triticale|spelt|graszoden|tarwe|spitskool|rogge|grasza|witte kool|koolza|aardbei|asperg|biesl|witte kool|bloemko|boerenko|rodekool|savooi|broccol|bladkool|courget|koolra|kroot|pompo|prei|rabarber|schorse|sluitko",
        ):
            value = "class4"
        if matches_pattern(crop_name, nat):
            value = "natuur"
        if matches_pattern(crop_name, bkw):
            value = "bkw"
        if matches_pattern(crop_name, r"witlof|peen") and soiltype_n is NutrientSoilGroupCode.SAND:
            value = "class0"
        return "class4" if value is None else value
    if nutrient is NutrientCode.POTASSIUM:
        value = None
        if matches_pattern(crop_name, grs):
            value = "gras"
        if matches_pattern(crop_name, nat):
            value = "natuur"
        if matches_pattern(crop_name, bkw):
            value = "bkw"
        if soiltype_n in {NutrientSoilGroupCode.SAND, NutrientSoilGroupCode.PEAT}:
            if matches_pattern(
                crop_name,
                r"broccoli|cichorei|^sla|aardappelen, consumptie|bieten, suiker|rode bieten|klaver|wikke|luzerne|uien|spinazie|spruit|wortel|peen|prei|augurk|knols|schorse|aardbei|vlas|karwij|kool",
            ):
                value = "class1"
            if matches_pattern(crop_name, r"aardappelen, poot|aardappelen, zetme|aardappelen, bestr|bloemkool"):
                value = "class2"
            if matches_pattern(crop_name, r"bieten, voeder"):
                value = "class3"
            if matches_pattern(
                crop_name,
                r"raapzaad|asperges|tagetes|granen|hennep|haver|sorghum|triticale|spelt|graszoden|tarwe|rogge|grasza|gerst|mais|corncob|snijmai|bonen|boon|erwt",
            ):
                value = "class4"
        if soil_code is AgriculturalSoilTypeCode.LOESS:
            if matches_pattern(
                crop_name,
                r"broccoli|bol|cichorei|^sla|bieten, voeder|aardappelen, consumptie|bieten, suiker|rode bieten|klaver|wikke|luzerne|uien|spinazie|spruit|wortel|peen|prei|augurk|knols|schorse|aardbei|vlas|karwij|kool",
            ):
                value = "class1"
            if matches_pattern(
                crop_name,
                r"aardappelen, poot|aardappelen, zetme|aardappelen, bestr|bloemkool|erwt|boon|bonen|luzerne|witlof|spruitkool",
            ):
                value = "class2"
            if matches_pattern(
                crop_name,
                r"raapzaad|blauwmaan|asperges|tagetes|granen|hennep|haver|sorghum|triticale|spelt|graszoden|tarwe|rogge|grasza|gerst|mais|corncob|snijmai|zaad",
            ):
                value = "class3"
        if soiltype_n is NutrientSoilGroupCode.CLAY:
            if matches_pattern(
                crop_name,
                r"witte kool|rodekool|aardappelen, consumptie|^ui|uien|peen|prei|knolsel|augurk|schorsen|aardbei",
            ):
                value = "class1"
            if matches_pattern(crop_name, r"bieten, suiker|rode bieten|^vlas|vezelvlas|karwij|asperge"):
                value = "class2"
            if matches_pattern(
                crop_name,
                r"luzerne|aardappelen, poot|aardappelen, zetme|aardappelen, bestr|bieten, voeder|peters|erwt|bonen|boon|klaver|wikke|luzene|witlof|bloemkool|spruitkool|bol",
            ):
                value = "class3"
            if matches_pattern(
                crop_name,
                r"raapzaad|blauwmaan|tagetes|granen|hennep|haver|sorghum|triticale|spelt|graszoden|tarwe|rogge|grasza|gerst|mais|corncob|snijmai|raapzaad|graszaad|koolzaad|kanarie|lijnzaad",
            ):
                value = "class4"
            if matches_pattern(crop_name, r"spinazie, productie"):
                value = "class5"
        return "class4" if value is None else value
    assert nutrient is NutrientCode.SULFUR
    value = None
    if matches_pattern(crop_name, grs):
        value = "gras"
    if matches_pattern(crop_name, nat):
        value = "natuur"
    if matches_pattern(crop_name, bkw):
        value = "bkw"
    if matches_pattern(crop_name, r"spruitkool|sluitkool"):
        value = "class1"
    if matches_pattern(crop_name, r"bloemkool|chinese kool|knolsel|koolz"):
        value = "class2"
    if matches_pattern(
        crop_name,
        r"peen|aardappelen, zetme|aardappelen, bestr|aardappelen, consumptie|boerenkool|broccoli|granen|hennep|haver|sorghum|triticale|spelt|graszoden|tarwe|rogge|grasza|gerst|mais|corncob|snijmai|prei|uien|^ui|zaaiui|erwt|boon|bonen",
    ):
        value = "class3"
    if matches_pattern(crop_name, r"aardappelen, poot|^sla|bieten, suiker|vlas"):
        value = "class4"
    return "class4" if value is None else value


__all__ = ["calc_cropclass"]
