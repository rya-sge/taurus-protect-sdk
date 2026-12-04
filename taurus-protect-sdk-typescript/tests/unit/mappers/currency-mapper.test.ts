/**
 * Unit tests for currency mapper functions.
 *
 * Fixtures come from the generated FromJSON (the wire as validatord sends it) or are typed as
 * the generated row, so a test cannot exercise a field the wire does not have. The mapper once
 * read isNative, isDisabled, price and priceCurrency, which the wire never sends; isDisabled in
 * particular read as "not disabled" for a currency whose `enabled` was false.
 */

import { currencyFromDto, currenciesFromDto } from '../../../src/mappers/currency';
import {
  TgvalidatordCurrencyFromJSON,
  type TgvalidatordCurrency,
} from '../../../src/internal/openapi/models/TgvalidatordCurrency';

describe('currencyFromDto', () => {
  it('should map every wire field', () => {
    const dto = TgvalidatordCurrencyFromJSON({
      id: 'USDC',
      symbol: 'USDC',
      name: 'USD Coin',
      displayName: 'USD Coin (ETH)',
      type: 'TOKEN',
      blockchain: 'ETH',
      network: 'mainnet',
      decimals: '6',
      coinTypeIndex: '60',
      contractAddress: '0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48',
      tokenID: '',
      wlcaId: '12',
      logo: 'https://example.com/usdc.png',
      isToken: true,
      isERC20: true,
      isFA12: false,
      isFA20: false,
      isNFT: false,
      isUTXOBased: false,
      isAccountBased: true,
      isFiat: false,
      hasStaking: false,
      enabled: false,
    });

    const result = currencyFromDto(dto)!;
    expect(result.id).toBe('USDC');
    expect(result.symbol).toBe('USDC');
    expect(result.name).toBe('USD Coin');
    expect(result.displayName).toBe('USD Coin (ETH)');
    expect(result.type).toBe('TOKEN');
    expect(result.blockchain).toBe('ETH');
    expect(result.network).toBe('mainnet');
    expect(result.decimals).toBe(6);
    expect(result.coinTypeIndex).toBe('60');
    expect(result.contractAddress).toBe('0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48');
    expect(result.wlcaId).toBe(12);
    expect(result.logo).toBe('https://example.com/usdc.png');
    expect(result.logoUrl).toBe('https://example.com/usdc.png');
    expect(result.isToken).toBe(true);
    expect(result.isERC20).toBe(true);
    expect(result.isAccountBased).toBe(true);
    expect(result.enabled).toBe(false);
  });

  it('should read the token id from the wire field tokenID', () => {
    const dto = TgvalidatordCurrencyFromJSON({ id: 'NFT-1', symbol: 'NFT', tokenID: '7' });
    expect(currencyFromDto(dto)?.tokenId).toBe('7');
  });

  it('should default enabled to true, and the flags to false, when the wire omits them', () => {
    const result = currencyFromDto({ id: 'BTC' } satisfies TgvalidatordCurrency)!;
    expect(result.enabled).toBe(true);
    expect(result.isToken).toBe(false);
    expect(result.hasStaking).toBe(false);
  });

  it('should return undefined for null input', () => {
    expect(currencyFromDto(null)).toBeUndefined();
  });

  it('should return undefined for undefined input', () => {
    expect(currencyFromDto(undefined)).toBeUndefined();
  });
});

describe('currenciesFromDto', () => {
  it('should map array of DTOs', () => {
    const dtos: TgvalidatordCurrency[] = [
      { id: 'BTC', symbol: 'BTC' },
      { id: 'ETH', symbol: 'ETH' },
    ];
    expect(currenciesFromDto(dtos).map((c) => c.symbol)).toEqual(['BTC', 'ETH']);
  });

  it('should return empty array for null input', () => {
    expect(currenciesFromDto(null)).toEqual([]);
  });

  it('should return empty array for undefined input', () => {
    expect(currenciesFromDto(undefined)).toEqual([]);
  });
});
