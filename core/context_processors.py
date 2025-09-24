from .cart import CART_SESSION_ID


def cart_context(request):
    session_cart = request.session.get(CART_SESSION_ID, {})
    cart_count = sum(item.get('quantity', 0) for item in session_cart.values())
    return {
        'cart_count': cart_count,
    }


