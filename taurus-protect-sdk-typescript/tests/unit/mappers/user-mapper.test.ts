/**
 * Unit tests for user mapper functions. Groups and tags have their own test files.
 *
 * Fixtures are typed as the generated row. The mapper once read `updatedAt` from names the wire
 * never sends; the real one is `updateDate`, so User.updatedAt was always undefined.
 */

import { userFromDto, usersFromDto, userAttributeFromDto } from '../../../src/mappers/user';
import type { TgvalidatordInternalUser } from '../../../src/internal/openapi/models/TgvalidatordInternalUser';
import type { InternalUserAttribute } from '../../../src/internal/openapi/models/InternalUserAttribute';
import { UserStatus } from '../../../src/models/user';

describe('userFromDto', () => {
  it('should map every wire field', () => {
    const dto: TgvalidatordInternalUser = {
      id: 'u-1',
      externalUserId: 'ext-1',
      email: 'jdoe@example.com',
      firstName: 'John',
      lastName: 'Doe',
      status: 'ACTIVE',
      roles: ['ADMIN', 'OPERATOR'],
      totpEnabled: true,
      publicKey: '-----BEGIN PUBLIC KEY-----',
      creationDate: new Date('2024-01-01T00:00:00Z'),
      updateDate: new Date('2024-06-01T00:00:00Z'),
      attributes: [{ id: 'a1', key: 'dept', value: 'IT' }],
      groups: [{ id: 'g-1', externalGroupId: 'team1', enforcedInRules: true }, { id: 'g-2' }],
      enforcedInRules: true,
      publicKeyEnforcedInRules: false,
    };

    expect(userFromDto(dto)).toEqual({
      id: 'u-1',
      externalUserId: 'ext-1',
      email: 'jdoe@example.com',
      firstName: 'John',
      lastName: 'Doe',
      status: UserStatus.ACTIVE,
      roles: ['ADMIN', 'OPERATOR'],
      totpEnabled: true,
      publicKey: '-----BEGIN PUBLIC KEY-----',
      createdAt: new Date('2024-01-01T00:00:00Z'),
      updatedAt: new Date('2024-06-01T00:00:00Z'),
      attributes: [{ id: 'a1', key: 'dept', value: 'IT' }],
      groupIds: ['g-1', 'g-2'],
      groups: [
        { id: 'g-1', externalGroupId: 'team1', enforcedInRules: true },
        { id: 'g-2', externalGroupId: undefined, enforcedInRules: undefined },
      ],
      enforcedInRules: true,
      publicKeyEnforcedInRules: false,
    });
  });

  it('should map status enum values', () => {
    const status = (s: string) => userFromDto({ id: '1', status: s } satisfies TgvalidatordInternalUser)!.status;
    expect(status('ACTIVE')).toBe(UserStatus.ACTIVE);
    expect(status('INACTIVE')).toBe(UserStatus.INACTIVE);
    expect(status('PENDING')).toBe(UserStatus.PENDING);
    expect(status('LOCKED')).toBe(UserStatus.LOCKED);
    expect(status('UNKNOWN')).toBeUndefined();
  });

  it('should return undefined for null input', () => {
    expect(userFromDto(null)).toBeUndefined();
  });

  it('should return undefined for undefined input', () => {
    expect(userFromDto(undefined)).toBeUndefined();
  });
});

describe('usersFromDto', () => {
  it('should map array of DTOs', () => {
    const dtos: TgvalidatordInternalUser[] = [
      { id: 'u-1', email: 'a@example.com' },
      { id: 'u-2', email: 'b@example.com' },
    ];
    expect(usersFromDto(dtos).map((u) => u.email)).toEqual(['a@example.com', 'b@example.com']);
  });

  it('should return empty array for null input', () => {
    expect(usersFromDto(null)).toEqual([]);
  });
});

describe('userAttributeFromDto', () => {
  it('should map fields', () => {
    const dto: InternalUserAttribute = { id: 'a1', key: 'dept', value: 'IT' };
    expect(userAttributeFromDto(dto)).toEqual({ id: 'a1', key: 'dept', value: 'IT' });
  });

  it('should return undefined for null input', () => {
    expect(userAttributeFromDto(null)).toBeUndefined();
  });
});
