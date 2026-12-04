"""Fee, ETH validator, stake account, exchange and blockchain mappers, from wire JSON.

Until 1.1.0 these Python models were invented shapes (FeeEstimate tiers, Validator commission,
StakingInfo rewards, Exchange balance, Blockchain native currency...): their mappers read field
names the generated types do not have, so the fields were always empty, and the tests passed
because they fed SimpleNamespace objects carrying the invented names. Every fixture here is a
generated model built from wire JSON (``from_dict``), so a test cannot feed a field the wire
does not have.
"""

from datetime import datetime, timezone

from taurus_protect._internal.openapi.models.tgvalidatord_blockchain_entity import (
    TgvalidatordBlockchainEntity,
)
from taurus_protect._internal.openapi.models.tgvalidatord_eth_validator_info import (
    TgvalidatordETHValidatorInfo,
)
from taurus_protect._internal.openapi.models.tgvalidatord_exchange import TgvalidatordExchange
from taurus_protect._internal.openapi.models.tgvalidatord_fee import TgvalidatordFee
from taurus_protect._internal.openapi.models.tgvalidatord_stake_account import (
    TgvalidatordStakeAccount,
)
from taurus_protect.models.blockchain import DOTBlockchainInfo, EVMBlockchainInfo, XTZBlockchainInfo
from taurus_protect.models.staking import ETHValidatorInfo, SolanaStakeAccount
from taurus_protect.services.blockchain_service import blockchain_from_dto
from taurus_protect.services.exchange_service import exchange_from_dto
from taurus_protect.services.fee_service import _fee_from_dto
from taurus_protect.services.staking_service import _eth_validator_from_dto, _stake_account_from_dto

T = datetime(2024, 6, 15, 12, 0, tzinfo=timezone.utc)
ISO = "2024-06-15T12:00:00Z"


def test_fee() -> None:
    fee = _fee_from_dto(
        TgvalidatordFee.from_dict(
            {
                "currencyId": "c-eth",
                "value": "21000",
                "denom": "wei",
                "currencyInfo": {"id": "c-eth", "symbol": "ETH"},
                "updateDate": ISO,
            }
        )
    )
    assert (fee.currency_id, fee.value, fee.denom, fee.update_date) == ("c-eth", "21000", "wei", T)
    assert fee.currency_info is not None and fee.currency_info.symbol == "ETH"
    assert _fee_from_dto(None) is None


def test_eth_validator() -> None:
    v = _eth_validator_from_dto(
        TgvalidatordETHValidatorInfo.from_dict(
            {
                "id": "v1",
                "pubkey": "0xabc",
                "status": "active_ongoing",
                "balance": "32000000000",
                "network": "mainnet",
                "provider": "figment",
                "addressID": "42",
            }
        )
    )
    assert v == ETHValidatorInfo(
        id="v1",
        pubkey="0xabc",
        status="active_ongoing",
        balance="32000000000",
        network="mainnet",
        provider="figment",
        address_id="42",
    )


def test_stake_account() -> None:
    a = _stake_account_from_dto(
        TgvalidatordStakeAccount.from_dict(
            {
                "id": "s1",
                "addressId": "42",
                "accountAddress": "Stake111",
                "createdAt": ISO,
                "updatedAt": ISO,
                "updatedAtBlock": "250000000",
                "accountType": "StakeAccountTypeSolana",
                "solanaStakeAccount": {
                    "derivationIndex": "0",
                    "state": "active",
                    "validatorAddress": "Vote111",
                    "activeBalance": "1000000000",
                    "inactiveBalance": "0",
                    "allowMerge": True,
                },
            }
        )
    )
    assert (a.id, a.address_id, a.account_address, a.account_type) == (
        "s1",
        "42",
        "Stake111",
        "StakeAccountTypeSolana",
    )
    assert (a.created_at, a.updated_at_block) == (T, "250000000")
    assert a.solana_stake_account == SolanaStakeAccount(
        derivation_index="0",
        state="active",
        validator_address="Vote111",
        active_balance="1000000000",
        inactive_balance="0",
        allow_merge=True,
    )


def test_exchange() -> None:
    e = exchange_from_dto(
        TgvalidatordExchange.from_dict(
            {
                "id": "x1",
                "exchange": "kraken",
                "account": "main",
                "currency": "BTC",
                "type": "spot",
                "totalBalance": "150000000",
                "status": "ok",
                "container": "c",
                "label": "Kraken BTC",
                "displayLabel": "Kraken (BTC)",
                "hasWLA": True,
                "baseCurrencyValuation": "9000000",
                "currencyInfo": {"id": "c-btc", "symbol": "BTC"},
                "creationDate": ISO,
                "updateDate": ISO,
            }
        )
    )
    assert (e.id, e.exchange, e.account, e.currency, e.type) == (
        "x1",
        "kraken",
        "main",
        "BTC",
        "spot",
    )
    assert (e.total_balance, e.label, e.display_label, e.has_wla) == (
        "150000000",
        "Kraken BTC",
        "Kraken (BTC)",
        True,
    )
    assert (e.base_currency_valuation, e.creation_date, e.update_date) == ("9000000", T, T)
    assert e.currency_info is not None and e.currency_info.id == "c-btc"


def test_blockchain_reads_the_symbol_and_the_chain_details() -> None:
    b = blockchain_from_dto(
        TgvalidatordBlockchainEntity.from_dict(
            {
                "symbol": "ETH",
                "name": "Ethereum",
                "network": "mainnet",
                "chainId": "1",
                "blackholeAddress": "0x000000000000000000000000000000000000dEaD",
                "confirmations": "12",
                "blockHeight": "20000000",
                "isLayer2Chain": False,
                "layer1Network": "",
                "baseCurrency": {"id": "c-eth", "symbol": "ETH"},
                "ethInfo": {"chainId": "1"},
            }
        )
    )
    # ``name`` used to hold the symbol; the symbol is ``symbol`` and ``name`` the display name.
    assert (b.id, b.symbol, b.name, b.network) == ("ETH_mainnet", "ETH", "Ethereum", "mainnet")
    assert (b.chain_id, b.confirmations, b.block_height, b.is_layer2_chain) == (
        "1",
        "12",
        "20000000",
        False,
    )
    assert b.base_currency is not None and b.base_currency.symbol == "ETH"
    assert b.evm_info == EVMBlockchainInfo(chain_id="1")


def test_blockchain_chain_specific_info() -> None:
    dot = blockchain_from_dto(
        TgvalidatordBlockchainEntity.from_dict(
            {
                "symbol": "DOT",
                "network": "mainnet",
                "dotInfo": {
                    "currentEra": "1500",
                    "maxNominations": "16",
                    "forkNumber": "2",
                    "forkMigratedAt": ISO,
                },
            }
        )
    )
    assert dot.dot_info == DOTBlockchainInfo(
        current_era="1500", max_nominations="16", fork_number="2", fork_migrated_at=T
    )
    xtz = blockchain_from_dto(
        TgvalidatordBlockchainEntity.from_dict(
            {"symbol": "XTZ", "network": "mainnet", "xtzInfo": {"currentCycle": "800"}}
        )
    )
    assert xtz.xtz_info == XTZBlockchainInfo(current_cycle="800")
    assert blockchain_from_dto(None) is None
