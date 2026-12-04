/**
 * Unit tests for webhook mapper functions.
 *
 * Fixtures are typed as the generated row, so a test cannot exercise a field the wire does
 * not have (the mapper once read secret, failureCount and lastFailureMessage).
 */

import { webhookFromDto, webhooksFromDto } from '../../../src/mappers/webhook';
import type { TgvalidatordWebhook } from '../../../src/internal/openapi/models/TgvalidatordWebhook';
import { WebhookStatus } from '../../../src/models/webhook';

describe('webhookFromDto', () => {
  it('should map every wire field', () => {
    const dto: TgvalidatordWebhook = {
      id: 'wh-1',
      url: 'https://example.com/webhook',
      type: 'TRANSACTION',
      status: 'ACTIVE',
      createdAt: new Date('2024-01-01T00:00:00Z'),
      updatedAt: new Date('2024-06-01T00:00:00Z'),
    };

    expect(webhookFromDto(dto)).toEqual({
      id: 'wh-1',
      url: 'https://example.com/webhook',
      events: ['TRANSACTION'],
      status: WebhookStatus.ACTIVE,
      createdAt: new Date('2024-01-01T00:00:00Z'),
      updatedAt: new Date('2024-06-01T00:00:00Z'),
    });
  });

  it('should handle status mapping', () => {
    const status = (s: string) => webhookFromDto({ id: '1', status: s } satisfies TgvalidatordWebhook)!.status;
    expect(status('ACTIVE')).toBe(WebhookStatus.ACTIVE);
    expect(status('ENABLED')).toBe(WebhookStatus.ACTIVE);
    expect(status('INACTIVE')).toBe(WebhookStatus.INACTIVE);
    expect(status('DISABLED')).toBe(WebhookStatus.INACTIVE);
    expect(status('FAILED')).toBe(WebhookStatus.FAILED);
    expect(status('UNKNOWN')).toBeUndefined();
  });

  it('should split a comma-separated type into events', () => {
    const dto: TgvalidatordWebhook = { id: 'wh-2', type: 'TRANSACTION, REQUEST' };
    expect(webhookFromDto(dto)!.events).toEqual(['TRANSACTION', 'REQUEST']);
  });

  it('should leave events undefined when the row has no type', () => {
    expect(webhookFromDto({ id: 'wh-3' } satisfies TgvalidatordWebhook)!.events).toBeUndefined();
  });

  it('should return undefined for null input', () => {
    expect(webhookFromDto(null)).toBeUndefined();
  });

  it('should return undefined for undefined input', () => {
    expect(webhookFromDto(undefined)).toBeUndefined();
  });
});

describe('webhooksFromDto', () => {
  it('should map array of DTOs', () => {
    const dtos: TgvalidatordWebhook[] = [
      { id: 'wh-1', url: 'https://a.example' },
      { id: 'wh-2', url: 'https://b.example' },
    ];
    expect(webhooksFromDto(dtos).map((w) => w.id)).toEqual(['wh-1', 'wh-2']);
  });

  it('should return empty array for null input', () => {
    expect(webhooksFromDto(null)).toEqual([]);
  });

  it('should return empty array for undefined input', () => {
    expect(webhooksFromDto(undefined)).toEqual([]);
  });
});
