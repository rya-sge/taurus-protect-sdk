/**
 * Unit tests for audit mapper functions.
 *
 * Fixtures are typed as the generated row, so a test cannot exercise a field the wire does
 * not have (the mapper once read entityId, description and ipAddress, which it never sends).
 */

import { auditTrailFromDto, auditTrailsFromDto } from '../../../src/mappers/audit';
import type { TgvalidatordAuditTrail } from '../../../src/internal/openapi/models/TgvalidatordAuditTrail';

describe('auditTrailFromDto', () => {
  it('should map every wire field', () => {
    const dto: TgvalidatordAuditTrail = {
      id: 'aud-1',
      entity: 'WALLET',
      action: 'CREATE',
      user: { id: 'u-1', email: 'admin@example.com', externalUserId: 'ext-u-1' },
      details: '{"walletId":"w-1"}',
      creationDate: new Date('2024-01-15T00:00:00Z'),
    };

    expect(auditTrailFromDto(dto)).toEqual({
      id: 'aud-1',
      entity: 'WALLET',
      action: 'CREATE',
      userId: 'u-1',
      userEmail: 'admin@example.com',
      externalUserId: 'ext-u-1',
      createdAt: new Date('2024-01-15T00:00:00Z'),
      details: { walletId: 'w-1' },
    });
  });

  it('should leave the actor empty when the row has no user', () => {
    const result = auditTrailFromDto({ id: 'aud-2' } satisfies TgvalidatordAuditTrail);
    expect(result!.userId).toBeUndefined();
    expect(result!.userEmail).toBeUndefined();
  });

  it('should leave details undefined when they are not a JSON object', () => {
    expect(auditTrailFromDto({ id: 'a', details: 'not-json' } satisfies TgvalidatordAuditTrail)!.details).toBeUndefined();
    expect(auditTrailFromDto({ id: 'b', details: '42' } satisfies TgvalidatordAuditTrail)!.details).toBeUndefined();
  });

  it('should return undefined for null input', () => {
    expect(auditTrailFromDto(null)).toBeUndefined();
  });

  it('should return undefined for undefined input', () => {
    expect(auditTrailFromDto(undefined)).toBeUndefined();
  });
});

describe('auditTrailsFromDto', () => {
  it('should map array of DTOs', () => {
    const dtos: TgvalidatordAuditTrail[] = [
      { id: '1', entity: 'WALLET' },
      { id: '2', entity: 'ADDRESS' },
    ];
    expect(auditTrailsFromDto(dtos).map((a) => a.entity)).toEqual(['WALLET', 'ADDRESS']);
  });

  it('should return empty array for null input', () => {
    expect(auditTrailsFromDto(null)).toEqual([]);
  });

  it('should return empty array for undefined input', () => {
    expect(auditTrailsFromDto(undefined)).toEqual([]);
  });
});
