"""Cart primitives for reusable storefront flows."""

from django.db import transaction


def get_or_create_cart(*, cart_model, user=None, session_key=None):
    if user and user.is_authenticated:
        cart, _ = cart_model.objects.get_or_create(user=user)
        return cart
    if session_key:
        cart, _ = cart_model.objects.get_or_create(session_key=session_key, user=None)
        return cart
    raise ValueError("Either user or session_key must be provided")


@transaction.atomic
def add_to_cart(*, cart, product_model, variant_model, product_id: int, quantity: int = 1, variant_id: int = None):
    product = product_model.objects.get(pk=product_id)
    variant = variant_model.objects.get(pk=variant_id) if variant_id else None
    item, created = cart.items.model.objects.get_or_create(
        cart=cart, product=product, variant=variant, defaults={"quantity": quantity}
    )
    if not created:
        item.quantity += quantity
        item.save(update_fields=["quantity"])
    return item


@transaction.atomic
def update_cart_item(*, cart, item_id: int, quantity: int):
    item = cart.items.model.objects.get(pk=item_id, cart=cart)
    if quantity <= 0:
        item.delete()
        return None
    item.quantity = quantity
    item.save(update_fields=["quantity"])
    return item


@transaction.atomic
def remove_from_cart(*, cart, item_id: int) -> None:
    cart.items.model.objects.filter(pk=item_id, cart=cart).delete()


def clear_cart(*, cart) -> None:
    cart.items.all().delete()
    cart.coupon = None
    cart.save(update_fields=["coupon"])
