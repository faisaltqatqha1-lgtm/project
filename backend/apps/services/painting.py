"""حساب تقديري لسعر أعمال الدهان حسب المساحة والنوع والجودة"""
from decimal import Decimal

# أسعار أساسية بالريال لكل متر مربع حسب نوع الدهان
BASE_RATES = {
    'interior': Decimal('15'),
    'exterior': Decimal('22'),
    'decorative': Decimal('35'),
}

QUALITY_MULTIPLIERS = {
    'economy': Decimal('0.85'),
    'medium': Decimal('1.0'),
    'premium': Decimal('1.45'),
}

PAINT_TYPE_LABELS = {
    'interior': 'داخلي 🏠',
    'exterior': 'خارجي 🏢',
    'decorative': 'ديكوري ✨',
}

QUALITY_LABELS = {
    'economy': 'اقتصادي 💵',
    'medium': 'متوسط ⚖️',
    'premium': 'فاخر 💎',
}


def calculate_paint_price(area_sqm: float, paint_type: str, paint_quality: str) -> Decimal:
    area = Decimal(str(area_sqm))
    base = BASE_RATES.get(paint_type, BASE_RATES['interior'])
    mult = QUALITY_MULTIPLIERS.get(paint_quality, QUALITY_MULTIPLIERS['medium'])
    return (area * base * mult).quantize(Decimal('0.01'))
