/**
 * Webhook mapper functions for converting OpenAPI DTOs to domain models.
 */

import type { Webhook } from '../models/webhook';
import { WebhookStatus } from '../models/webhook';
import type { TgvalidatordWebhook } from '../internal/openapi/models/TgvalidatordWebhook';
import { safeDate, safeMap, safeString } from './base';

/**
 * Maps a webhook status string to WebhookStatus enum.
 */
function mapWebhookStatus(status: string | undefined): WebhookStatus | undefined {
  if (!status) {
    return undefined;
  }
  const upper = status.toUpperCase();
  switch (upper) {
    case 'ACTIVE':
    case 'ENABLED':
      return WebhookStatus.ACTIVE;
    case 'INACTIVE':
    case 'DISABLED':
      return WebhookStatus.INACTIVE;
    case 'FAILED':
      return WebhookStatus.FAILED;
    default:
      return undefined;
  }
}

/**
 * Maps a webhook DTO to a Webhook domain model.
 */
export function webhookFromDto(dto: unknown): Webhook | undefined {
  if (!dto || typeof dto !== 'object') {
    return undefined;
  }

  // Typed on the generated row so the compiler rejects a field the wire does not have:
  // reading through a Record let isDisabled, price, … compile and stay forever undefined.
  const d = dto as TgvalidatordWebhook;
  // The wire carries the subscribed event types as one comma-separated string.
  const events = d.type ? d.type.split(',').map((e) => e.trim()) : undefined;

  return {
    id: safeString(d.id),
    url: safeString(d.url),
    events,
    status: mapWebhookStatus(safeString(d.status)),
    createdAt: safeDate(d.createdAt),
    updatedAt: safeDate(d.updatedAt),
  };
}

/**
 * Maps an array of webhook DTOs to Webhook domain models.
 */
export function webhooksFromDto(dtos: unknown[] | null | undefined): Webhook[] {
  return safeMap(dtos, webhookFromDto);
}
