/**
 * User, Group, and Tag mapper functions for converting OpenAPI DTOs to domain models.
 */

import type { Group, GroupUser, Tag, User, UserAttribute, UserGroup } from '../models/user';
import { UserStatus } from '../models/user';
import type { InternalUserAttribute } from '../internal/openapi/models/InternalUserAttribute';
import type { TgvalidatordInternalGroup } from '../internal/openapi/models/TgvalidatordInternalGroup';
import type { TgvalidatordInternalGroupUser } from '../internal/openapi/models/TgvalidatordInternalGroupUser';
import type { TgvalidatordInternalUser } from '../internal/openapi/models/TgvalidatordInternalUser';
import type { TgvalidatordInternalUserGroup } from '../internal/openapi/models/TgvalidatordInternalUserGroup';
import type { TgvalidatordTag } from '../internal/openapi/models/TgvalidatordTag';
import { safeBool, safeDate, safeMap, safeString } from './base';

// Every mapper below reads its row through the generated type, so the compiler rejects a field
// the wire does not have. Reading through a Record let `updatedAt` compile against names the
// wire never sends (the real one is `updateDate`), so it was always undefined.

/**
 * Maps a list of membership objects. A list of bare IDs (or anything else) maps to
 * undefined rather than to an empty membership list.
 */
function membershipsFromDto<T>(value: unknown, mapper: (dto: unknown) => T | undefined): T[] | undefined {
  if (!Array.isArray(value) || !value.every((item) => item !== null && typeof item === 'object')) {
    return undefined;
  }
  return safeMap(value, mapper);
}

/**
 * Reads IDs from a list of bare IDs or, as validatord sends memberships, of objects with an `id`.
 */
function idsFromDto(value: unknown): string[] | undefined {
  if (!Array.isArray(value)) {
    return undefined;
  }
  const ids: string[] = [];
  for (const item of value) {
    const id =
      item !== null && typeof item === 'object' ? safeString((item as Record<string, unknown>).id) : safeString(item);
    if (id !== undefined) {
      ids.push(id);
    }
  }
  return ids;
}

function userGroupFromDto(dto: unknown): UserGroup | undefined {
  if (!dto || typeof dto !== 'object') {
    return undefined;
  }

  const d = dto as TgvalidatordInternalUserGroup;
  return {
    id: safeString(d.id),
    externalGroupId: safeString(d.externalGroupId),
    enforcedInRules: safeBool(d.enforcedInRules),
  };
}

function groupUserFromDto(dto: unknown): GroupUser | undefined {
  if (!dto || typeof dto !== 'object') {
    return undefined;
  }

  const d = dto as TgvalidatordInternalGroupUser;
  return {
    id: safeString(d.id),
    externalUserId: safeString(d.externalUserId),
    enforcedInRules: safeBool(d.enforcedInRules),
  };
}

/**
 * Maps a user attribute DTO to a UserAttribute domain model.
 */
export function userAttributeFromDto(dto: unknown): UserAttribute | undefined {
  if (!dto || typeof dto !== 'object') {
    return undefined;
  }

  const d = dto as InternalUserAttribute;
  return {
    id: safeString(d.id),
    key: safeString(d.key),
    value: safeString(d.value),
  };
}

/**
 * Maps a user status string to UserStatus enum.
 */
function mapUserStatus(status: string | undefined): UserStatus | undefined {
  if (!status) {
    return undefined;
  }
  const upper = status.toUpperCase();
  switch (upper) {
    case 'ACTIVE':
      return UserStatus.ACTIVE;
    case 'INACTIVE':
      return UserStatus.INACTIVE;
    case 'PENDING':
      return UserStatus.PENDING;
    case 'LOCKED':
      return UserStatus.LOCKED;
    default:
      return undefined;
  }
}

/**
 * Maps a user DTO to a User domain model.
 */
export function userFromDto(dto: unknown): User | undefined {
  if (!dto || typeof dto !== 'object') {
    return undefined;
  }

  const d = dto as TgvalidatordInternalUser;

  return {
    id: safeString(d.id),
    externalUserId: safeString(d.externalUserId),
    email: safeString(d.email),
    firstName: safeString(d.firstName),
    lastName: safeString(d.lastName),
    status: mapUserStatus(safeString(d.status)),
    roles: d.roles,
    totpEnabled: safeBool(d.totpEnabled),
    publicKey: safeString(d.publicKey),
    createdAt: safeDate(d.creationDate),
    updatedAt: safeDate(d.updateDate),
    attributes: d.attributes ? safeMap(d.attributes, userAttributeFromDto) : undefined,
    groupIds: idsFromDto(d.groups),
    groups: membershipsFromDto(d.groups, userGroupFromDto),
    enforcedInRules: safeBool(d.enforcedInRules),
    publicKeyEnforcedInRules: safeBool(d.publicKeyEnforcedInRules),
  };
}

/**
 * Maps an array of user DTOs to User domain models.
 */
export function usersFromDto(dtos: unknown[] | null | undefined): User[] {
  return safeMap(dtos, userFromDto);
}

/**
 * Maps a group DTO to a Group domain model.
 */
export function groupFromDto(dto: unknown): Group | undefined {
  if (!dto || typeof dto !== 'object') {
    return undefined;
  }

  const d = dto as TgvalidatordInternalGroup;

  return {
    id: safeString(d.id),
    externalGroupId: safeString(d.externalGroupId),
    name: safeString(d.name),
    description: safeString(d.description),
    userIds: idsFromDto(d.users),
    users: membershipsFromDto(d.users, groupUserFromDto),
    enforcedInRules: safeBool(d.enforcedInRules),
    createdAt: safeDate(d.creationDate),
    updatedAt: safeDate(d.updateDate),
  };
}

/**
 * Maps an array of group DTOs to Group domain models.
 */
export function groupsFromDto(dtos: unknown[] | null | undefined): Group[] {
  return safeMap(dtos, groupFromDto);
}

/**
 * Maps a tag DTO to a Tag domain model.
 */
export function tagFromDto(dto: unknown): Tag | undefined {
  if (!dto || typeof dto !== 'object') {
    return undefined;
  }

  const d = dto as TgvalidatordTag;
  return {
    id: safeString(d.id),
    name: safeString(d.value),
    color: safeString(d.color),
    createdAt: safeDate(d.creationDate),
  };
}

/**
 * Maps an array of tag DTOs to Tag domain models.
 */
export function tagsFromDto(dtos: unknown[] | null | undefined): Tag[] {
  return safeMap(dtos, tagFromDto);
}
