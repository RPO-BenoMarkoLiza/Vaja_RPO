"""Simulated card payments. No real card is accepted and nothing leaves the server."""
from django.utils.translation import gettext_lazy as _


# Card number -> reason for the decline, or None when the charge succeeds.
TEST_CARDS = {
    '4242424242424242': None,
    '4000000000000002': _('The card was declined.'),
    '4000000000009995': _('The card has insufficient funds.'),
}


def charge_card(card_number):
    """Return None on success, otherwise the reason for the decline."""
    return TEST_CARDS[card_number]
