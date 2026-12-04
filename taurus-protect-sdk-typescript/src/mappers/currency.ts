/**
 * Currency mapper functions for converting OpenAPI DTOs to domain models.
 */

import type { Currency } from '../models/currency';
import type { TgvalidatordCurrency } from '../internal/openapi/models/TgvalidatordCurrency';
import { safeBoolDefault, safeInt, safeMap, safeString } from './base';

/**
 * Maps a currency DTO to a Currency domain model.
 */
export function currencyFromDto(dto: unknown): Currency | undefined {
  if (!dto || typeof dto !== 'object') {
    return undefined;
  }

  // Typed on the generated row so the compiler rejects a field the wire does not have:
  // reading through a Record let isDisabled, price, … compile and stay forever undefined.
  const d = dto as TgvalidatordCurrency;
  return {
    id: safeString(d.id),
    symbol: safeString(d.symbol),
    name: safeString(d.name),
    displayName: safeString(d.displayName),
    type: safeString(d.type),
    blockchain: safeString(d.blockchain),
    network: safeString(d.network),
    decimals: safeInt(d.decimals),
    coinTypeIndex: safeString(d.coinTypeIndex),
    contractAddress: safeString(d.contractAddress),
    tokenId: safeString(d.tokenID),
    wlcaId: safeInt(d.wlcaId),
    logo: safeString(d.logo),
    isToken: safeBoolDefault(d.isToken, false),
    isERC20: safeBoolDefault(d.isERC20, false),
    isFA12: safeBoolDefault(d.isFA12, false),
    isFA20: safeBoolDefault(d.isFA20, false),
    isNFT: safeBoolDefault(d.isNFT, false),
    isUTXOBased: safeBoolDefault(d.isUTXOBased, false),
    isAccountBased: safeBoolDefault(d.isAccountBased, false),
    isFiat: safeBoolDefault(d.isFiat, false),
    hasStaking: safeBoolDefault(d.hasStaking, false),
    enabled: safeBoolDefault(d.enabled, true),
    logoUrl: safeString(d.logo),
  };
}

/**
 * Maps an array of currency DTOs to Currency domain models.
 */
export function currenciesFromDto(dtos: unknown[] | null | undefined): Currency[] {
  return safeMap(dtos, currencyFromDto);
}
