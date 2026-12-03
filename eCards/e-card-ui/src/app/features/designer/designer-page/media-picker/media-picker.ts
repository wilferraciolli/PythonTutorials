import {
  ChangeDetectionStrategy,
  Component,
  computed,
  inject,
  input,
  output,
  resource,
  signal,
} from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { TranslocoDirective } from '@jsverse/transloco';

import { errorMessage } from '../../../../core/api/api-error';
import { LanguageStore } from '../../../../core/i18n/language.store';
import { apiUrl } from '../../../../core/api/api-url';
import { MediaApi } from '../../../../core/api/ecards-api';
import { Media, MediaRef } from '../../../../core/api/models';
import { valueOf } from '../../../../core/api/resource-value';

const MAX_BYTES = 8 * 1024 * 1024;
const ACCEPT = 'image/jpeg,image/png,image/gif,image/webp,video/mp4,video/webm';

/** Choose one of your uploads for a spot on the card, or upload a new one. */
@Component({
  selector: 'app-media-picker',
  imports: [MatButtonModule, MatIconModule, MatProgressSpinnerModule, TranslocoDirective],
  templateUrl: './media-picker.html',
  styleUrl: './media-picker.scss',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class MediaPicker {
  private readonly language = inject(LanguageStore);
  readonly label = input.required<string>();
  readonly selected = input<MediaRef | null>(null);
  readonly disabled = input(false);
  readonly selectedChange = output<MediaRef | null>();

  private readonly mediaApi = inject(MediaApi);
  protected readonly accept = ACCEPT;
  protected readonly library = resource({ loader: () => this.mediaApi.list() });
  // Only pictures and animations: sounds have their own picker.
  protected readonly libraryValue = computed(() =>
    valueOf(this.library)?.filter((media) => media.kind !== 'AUDIO'),
  );
  protected readonly showLibrary = signal(false);
  protected readonly uploading = signal(false);
  protected readonly error = signal<string | null>(null);

  protected src(href: string): string {
    return apiUrl(href);
  }

  protected isVideo(contentType: string): boolean {
    return contentType.startsWith('video/');
  }

  protected toRef(media: Media): MediaRef {
    return {
      id: media.id,
      kind: media.kind,
      contentType: media.contentType,
      href: media.links['content'].href,
    };
  }

  protected choose(media: Media): void {
    this.selectedChange.emit(this.toRef(media));
    this.showLibrary.set(false);
  }

  protected async upload(event: Event): Promise<void> {
    const inputElement = event.target as HTMLInputElement;
    const file = inputElement.files?.[0];
    inputElement.value = '';
    if (!file) return;
    if (file.size > MAX_BYTES) {
      this.error.set(this.language.t('common.fileTooBig'));
      return;
    }
    this.uploading.set(true);
    this.error.set(null);
    try {
      const media = await this.mediaApi.upload(file);
      this.library.reload();
      this.selectedChange.emit(this.toRef(media));
    } catch (error) {
      this.error.set(errorMessage(error));
    } finally {
      this.uploading.set(false);
    }
  }
}
