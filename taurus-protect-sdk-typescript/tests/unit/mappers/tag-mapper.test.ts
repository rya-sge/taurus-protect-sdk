/**
 * Unit tests for tag mapper functions (tagFromDto, tagsFromDto from the user mapper module).
 *
 * Fixtures are typed as the generated row: the wire names the tag `value` and its date
 * `creationDate`, and nothing else.
 */

import { tagFromDto, tagsFromDto } from '../../../src/mappers/user';
import type { TgvalidatordTag } from '../../../src/internal/openapi/models/TgvalidatordTag';

describe('tagFromDto', () => {
  it('should map every wire field', () => {
    const dto: TgvalidatordTag = {
      id: 'tag-1',
      value: 'Important',
      color: '#FF0000',
      creationDate: new Date('2024-01-15T10:30:00Z'),
    };

    expect(tagFromDto(dto)).toEqual({
      id: 'tag-1',
      name: 'Important',
      color: '#FF0000',
      createdAt: new Date('2024-01-15T10:30:00Z'),
    });
  });

  it('should return undefined for null input', () => {
    expect(tagFromDto(null)).toBeUndefined();
  });

  it('should return undefined for undefined input', () => {
    expect(tagFromDto(undefined)).toBeUndefined();
  });

  it('should return undefined for non-object input', () => {
    expect(tagFromDto('not-an-object')).toBeUndefined();
    expect(tagFromDto(123)).toBeUndefined();
  });

  it('should handle empty object', () => {
    expect(tagFromDto({})).toEqual({
      id: undefined,
      name: undefined,
      color: undefined,
      createdAt: undefined,
    });
  });
});

describe('tagsFromDto', () => {
  it('should map array of DTOs', () => {
    const dtos: TgvalidatordTag[] = [
      { id: 'tag-1', value: 'Tag A', color: '#FF0000' },
      { id: 'tag-2', value: 'Tag B', color: '#00FF00' },
      { id: 'tag-3', value: 'Tag C', color: '#0000FF' },
    ];
    const result = tagsFromDto(dtos);
    expect(result.map((t) => t.name)).toEqual(['Tag A', 'Tag B', 'Tag C']);
    expect(result[1].color).toBe('#00FF00');
  });

  it('should return empty array for null input', () => {
    expect(tagsFromDto(null)).toEqual([]);
  });

  it('should return empty array for undefined input', () => {
    expect(tagsFromDto(undefined)).toEqual([]);
  });

  it('should filter out invalid entries', () => {
    const dtos = [{ id: 'tag-1', value: 'Valid' }, null, undefined, { id: 'tag-2', value: 'Also Valid' }];
    expect(tagsFromDto(dtos as unknown[])).toHaveLength(2);
  });
});
