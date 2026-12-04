/**
 * Audit mapper functions for converting OpenAPI DTOs to domain models.
 */

import type { AuditTrail } from '../models/audit';
import type { TgvalidatordAuditTrail } from '../internal/openapi/models/TgvalidatordAuditTrail';
import { safeDate, safeMap, safeString } from './base';

/**
 * Maps an audit trail DTO to an AuditTrail domain model.
 */
export function auditTrailFromDto(dto: unknown): AuditTrail | undefined {
  if (!dto || typeof dto !== 'object') {
    return undefined;
  }

  // Typed on the generated row so the compiler rejects a field the wire does not have:
  // reading through a Record let isDisabled, price, … compile and stay forever undefined.
  const d = dto as TgvalidatordAuditTrail;

  // `details` is a JSON string on the wire.
  let details: Record<string, unknown> | undefined;
  if (d.details) {
    try {
      const parsed: unknown = JSON.parse(d.details);
      if (parsed !== null && typeof parsed === 'object') {
        details = parsed as Record<string, unknown>;
      }
    } catch {
      // Not JSON: leave details undefined.
    }
  }

  return {
    id: safeString(d.id),
    entity: safeString(d.entity),
    action: safeString(d.action),
    // The wire row carries the actor as a nested `user` object (TgvalidatordUserInfo).
    userId: safeString(d.user?.id),
    userEmail: safeString(d.user?.email),
    externalUserId: safeString(d.user?.externalUserId),
    createdAt: safeDate(d.creationDate),
    details,
  };
}

/**
 * Maps an array of audit trail DTOs to AuditTrail domain models.
 */
export function auditTrailsFromDto(dtos: unknown[] | null | undefined): AuditTrail[] {
  return safeMap(dtos, auditTrailFromDto);
}
