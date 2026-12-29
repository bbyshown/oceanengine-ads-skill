"""Portable product selling-point rules shared by standard and smart creation."""
import json


def weighted_length(value):
    return sum(1 if ch.isascii() else 2 for ch in value) / 2


def validate_selling_points(values, *, template_version='request', field='product_info.selling_points'):
    if not isinstance(values, list) or not 1 <= len(values) <= 10:
        raise ValueError(json.dumps({'field': field, 'error': 'requires_1_to_10_items',
                                     'template_version': template_version}))
    for index, value in enumerate(values):
        length = weighted_length(value) if isinstance(value, str) else None
        if (not isinstance(value, str) or not value or value != value.strip()
                or not value.isprintable() or not 6 <= length <= 9):
            raise ValueError(json.dumps({'field': field, 'index': index, 'actual_length': length,
                'minimum': 6, 'maximum': 9, 'ascii_weight': 0.5,
                'template_version': template_version, 'error': 'invalid_selling_point'}, ensure_ascii=False))
