import { Resource } from '@angular/core';

/**
 * A resource's value, or undefined while loading or after an error.
 * `resource.value()` throws in the error state, so templates and computeds
 * read through this and check `resource.error()` for the error screen.
 */
export function valueOf<T>(resource: Resource<T>): T | undefined {
  return resource.hasValue() ? resource.value() : undefined;
}
