"""Pledge, pledge-action and pledge-withdrawal trails, from wire JSON.

Until 1.1.0 they read ``actor`` and ``timestamp``, which the API does not send: the actor is the
participant (pledge and withdrawal trails) or the user (pledge-action trail), and the time is
``createdAt``.
"""

from taurus_protect._internal.openapi.models.tgvalidatord_tn_pledge_action_trail import (
    TgvalidatordTnPledgeActionTrail,
)
from taurus_protect._internal.openapi.models.tgvalidatord_tn_pledge_trail import (
    TgvalidatordTnPledgeTrail,
)
from taurus_protect._internal.openapi.models.tgvalidatord_tn_pledge_withdrawal_trail import (
    TgvalidatordTnPledgeWithdrawalTrail,
)
from taurus_protect.mappers.taurus_network.pledge import (
    pledge_action_trail_from_dto,
    pledge_trail_from_dto,
    pledge_withdrawal_trail_from_dto,
)

ISO = "2024-06-15T12:00:00Z"


def test_pledge_trail() -> None:
    t = pledge_trail_from_dto(
        TgvalidatordTnPledgeTrail.from_dict(
            {
                "id": "1",
                "action": "CREATE",
                "participantID": "p-9",
                "comment": "c",
                "createdAt": ISO,
            }
        )
    )
    assert (t.action, t.actor, t.comment) == ("CREATE", "p-9", "c") and t.timestamp is not None


def test_pledge_action_trail() -> None:
    t = pledge_action_trail_from_dto(
        TgvalidatordTnPledgeActionTrail.from_dict(
            {"id": "2", "action": "APPROVE", "userID": "u-3", "createdAt": ISO}
        )
    )
    assert (t.action, t.actor) == ("APPROVE", "u-3") and t.timestamp is not None


def test_pledge_withdrawal_trail() -> None:
    t = pledge_withdrawal_trail_from_dto(
        TgvalidatordTnPledgeWithdrawalTrail.from_dict(
            {"id": "3", "action": "WITHDRAW", "participantID": "p-1", "createdAt": ISO}
        )
    )
    assert (t.action, t.actor) == ("WITHDRAW", "p-1") and t.timestamp is not None
