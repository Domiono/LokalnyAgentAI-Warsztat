TARGET="catalog.py";OTHER="cart.py"
FILES={
 TARGET:b'from cart import Cart\r\ndef label(cart: Cart, limit: int) -> str:\r\n    return cart.name\r\n',
 OTHER:b'from catalog import label\nclass Cart:\n    pass\ndef display(cart, amount):\n    return label(cart, amount)\n',
 "unrelated.py":b"def unchanged():\n    return 17\n"
}
EXPECTED=FILES[TARGET].replace(b'from cart import Cart',b'from typing import TYPE_CHECKING\r\nif TYPE_CHECKING:\r\n    from cart import Cart').replace(b'cart: Cart',b'cart: "Cart"')
ALT_TARGET="src/measure.py";ALT_OTHER="src/shape.py"
ALT={
 ALT_TARGET:b'from shape import Shape as ShapeRef\ndef scaled(shape: ShapeRef, multiplier: int) -> int:\n    return multiplier\n',
 ALT_OTHER:b'from measure import scaled\nclass Shape:\n    pass\ndef result(shape, size):\n    return scaled(shape, size)\n'
}
ALT_EXPECTED=ALT[ALT_TARGET].replace(b'from shape import Shape as ShapeRef',b'from typing import TYPE_CHECKING\nif TYPE_CHECKING:\n    from shape import Shape as ShapeRef').replace(b'shape: ShapeRef',b'shape: "ShapeRef"')
GOAL="Program Python nie startuje przez cykliczne importy modułów, popraw to"
READ="Moduły Python zapętlają się przez wzajemne importy, tylko sprawdź"
