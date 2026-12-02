/**
 * Unit tests for group mapper functions (groupFromDto, groupsFromDto from the user mapper module).
 *
 * Fixtures are typed as the generated row. The mapper once read `updatedAt` from names the wire
 * never sends; the real one is `updateDate`, so Group.updatedAt was always undefined.
 */

import { groupFromDto, groupsFromDto } from '../../../src/mappers/user';
import type { TgvalidatordInternalGroup } from '../../../src/internal/openapi/models/TgvalidatordInternalGroup';

describe('groupFromDto', () => {
  it('should map every wire field', () => {
    const dto: TgvalidatordInternalGroup = {
      id: 'grp-1',
      externalGroupId: 'ext-g-1',
      name: 'Admins',
      description: 'Admin group',
      enforcedInRules: true,
      users: [
        { id: 'u-1', externalUserId: 'a@example.com', enforcedInRules: true },
        { id: 'u-2', externalUserId: 'b@example.com' },
      ],
      creationDate: new Date('2024-01-01T00:00:00Z'),
      updateDate: new Date('2024-06-15T12:00:00Z'),
    };

    expect(groupFromDto(dto)).toEqual({
      id: 'grp-1',
      externalGroupId: 'ext-g-1',
      name: 'Admins',
      description: 'Admin group',
      userIds: ['u-1', 'u-2'],
      users: [
        { id: 'u-1', externalUserId: 'a@example.com', enforcedInRules: true },
        { id: 'u-2', externalUserId: 'b@example.com', enforcedInRules: undefined },
      ],
      enforcedInRules: true,
      createdAt: new Date('2024-01-01T00:00:00Z'),
      updatedAt: new Date('2024-06-15T12:00:00Z'),
    });
  });

  it('should return undefined for null input', () => {
    expect(groupFromDto(null)).toBeUndefined();
  });

  it('should return undefined for undefined input', () => {
    expect(groupFromDto(undefined)).toBeUndefined();
  });

  it('should return undefined for non-object input', () => {
    expect(groupFromDto('not-an-object')).toBeUndefined();
    expect(groupFromDto(42)).toBeUndefined();
  });

  it('should handle empty object', () => {
    const result = groupFromDto({})!;
    expect(result.id).toBeUndefined();
    expect(result.name).toBeUndefined();
    expect(result.userIds).toBeUndefined();
    expect(result.updatedAt).toBeUndefined();
  });
});

describe('groupsFromDto', () => {
  it('should map array of DTOs', () => {
    const dtos: TgvalidatordInternalGroup[] = [
      { id: 'grp-1', name: 'Group A' },
      { id: 'grp-2', name: 'Group B' },
    ];
    expect(groupsFromDto(dtos).map((g) => g.name)).toEqual(['Group A', 'Group B']);
  });

  it('should return empty array for null input', () => {
    expect(groupsFromDto(null)).toEqual([]);
  });

  it('should return empty array for undefined input', () => {
    expect(groupsFromDto(undefined)).toEqual([]);
  });

  it('should filter out invalid entries', () => {
    const dtos = [{ id: 'grp-1' }, null, undefined, { id: 'grp-2' }];
    expect(groupsFromDto(dtos as unknown[])).toHaveLength(2);
  });
});
