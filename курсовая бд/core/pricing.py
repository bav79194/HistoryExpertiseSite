from decimal import Decimal, ROUND_HALF_UP
from rest_framework.exceptions import ValidationError
import ast

DEFAULT_FORMULA = 'rate * area_m2 * work_factor * plot_factor'


def evaluate_formula(formula, values):
    """Arithmetic only: no eval, function calls, attributes or exponentiation."""
    try:
        tree = ast.parse(formula, mode='eval')
        if len(formula) > 500 or len(list(ast.walk(tree))) > 100:
            raise ValueError('Формула слишком сложная.')

        def visit(node):
            if isinstance(node, ast.Name) and node.id in values:
                return values[node.id]
            if isinstance(node, ast.Constant) and type(node.value) in (int, float):
                return Decimal(ast.get_source_segment(formula, node))
            if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
                value = visit(node.operand)
                return -value if isinstance(node.op, ast.USub) else value
            if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Sub, ast.Mult, ast.Div)):
                left, right = visit(node.left), visit(node.right)
                if isinstance(node.op, ast.Add): result = left + right
                elif isinstance(node.op, ast.Sub): result = left - right
                elif isinstance(node.op, ast.Mult): result = left * right
                else: result = left / right
                if not result.is_finite() or abs(result) > Decimal('1e24'):
                    raise ValueError('Результат формулы слишком большой.')
                return result
            raise ValueError('Используйте только rate, area_m2, work_factor, plot_factor, числа и операции + - * /.')

        result = visit(tree.body)
        if not result.is_finite() or result < 0:
            raise ValueError('Стоимость не может быть отрицательной или бесконечной.')
        return result
    except (SyntaxError, ArithmeticError, RecursionError) as exc:
        raise ValueError('Проверьте формулу: синтаксис, деление на ноль или слишком большие числа.') from exc


def calculate_estimate(*, area, work_type, area_type, area_size, size_unit):
    """Use Decimal throughout; rates are rubles per square metre."""
    size = area_size * (Decimal('10000') if size_unit == 'ha' else Decimal('1'))
    from .models import PricingSettings
    settings = PricingSettings.objects.first()
    if area is None:
        if not settings or settings.base_max_rate <= 0:
            raise ValidationError({'detail': 'Администратор ещё не настроил базовый тариф.'})
        class BaseRate: pass
        area = BaseRate()
        area.min_cost, area.max_cost = settings.base_min_rate, settings.base_max_rate
    if area.min_cost < 0 or area.max_cost < area.min_cost:
        raise ValidationError({'area': 'Для зоны неверно настроены тарифы. Свяжитесь с администратором.'})
    if area.max_cost == 0:
        raise ValidationError({'area': 'Для зоны ещё не настроены тарифы.'})
    factor = work_type.price_multiplier * area_type.price_multiplier
    if factor <= 0:
        raise ValidationError('Неверно настроены коэффициенты стоимости.')
    formula = settings.formula if settings else DEFAULT_FORMULA
    values = {'area_m2': size, 'work_factor': work_type.price_multiplier, 'plot_factor': area_type.price_multiplier}
    try:
        low = evaluate_formula(formula, {**values, 'rate': area.min_cost}).quantize(Decimal('.01'), rounding=ROUND_HALF_UP)
        high = evaluate_formula(formula, {**values, 'rate': area.max_cost}).quantize(Decimal('.01'), rounding=ROUND_HALF_UP)
    except (ValueError, ArithmeticError) as exc:
        raise ValidationError({'detail': 'Не удалось рассчитать стоимость по настроенной формуле. Обратитесь к администратору.'}) from exc
    if high < low:
        raise ValidationError({'detail': 'Формула даёт максимальную стоимость ниже минимальной. Обратитесь к администратору.'})
    if high > Decimal('9999999999999999.99'):
        raise ValidationError({'area_size': 'Слишком большая площадь для расчёта.'})
    return {'estimated_min': low, 'estimated_max': high}
