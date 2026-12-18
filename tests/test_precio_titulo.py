"""El precio de una oferta sacado del título no puede ser una cifra que no es el precio («Over $200 Worth», «$30 Off»)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
import engines  # noqa: E402

CASOS = {
    "Macy’s Beauty Sale | Over $200 Worth of Clinique Products Just $58.80 Shipped": 58.80,
    "Lowe’s Has Carhartt Hoodies – They’re OVER $30 Off AND Get Free Shipping!": None,
    "Over 150 Amazon Stocking Stuffer Ideas & They’re ALL Under $10!": None,
    "Flexispot Adjustable Standing Desk Just $84.99 Shipped on Staples.com (Reg. $160)": 84.99,
    "Progresso Soup Only $1 Shipped on Amazon": 1.0,
    "This $19.98 Disney VHS Boxed Throw Blanket at Sam’s Club": 19.98,
    "Petco Holiday Treats & Chews Sale for $2.70 + free shipping w/ $49": 2.70,
    "Up to 75% Off Old Navy Clearance | Styles from $2.47 (Reg. $10)": 2.47,
    "Score Discounted Gift Cards at Dollar General": None,
}


def test_precio_del_titulo():
    for titulo, esperado in CASOS.items():
        assert engines.price_from_title(titulo) == esperado, titulo
