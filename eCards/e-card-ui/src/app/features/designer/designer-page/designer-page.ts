import {
  ChangeDetectionStrategy,
  Component,
  DestroyRef,
  computed,
  inject,
  input,
  linkedSignal,
  resource,
  signal,
} from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatIconModule } from '@angular/material/icon';
import { MatInputModule } from '@angular/material/input';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { MatSelectModule } from '@angular/material/select';
import { MatSlideToggleModule } from '@angular/material/slide-toggle';
import { Router, RouterLink } from '@angular/router';
import { TranslocoDirective } from '@jsverse/transloco';

import { errorMessage } from '../../../core/api/api-error';
import { CardsApi, TemplatesApi } from '../../../core/api/ecards-api';
import { AppLanguage, LANGUAGES, LanguageStore } from '../../../core/i18n/language.store';
import {
  Card,
  CardEffects,
  CardFont,
  CardUpdate,
  FrontArt,
  MediaRef,
  MusicTrack,
  TemplateConfig,
} from '../../../core/api/models';
import { CardText, FONT_FAMILIES } from '../../../shared/card3d/card-art';
import { CardStage } from '../../../shared/card-stage/card-stage';
import { DictationStore } from '../../../shared/dictation/dictation.store';
import { mergeDictation } from '../../../shared/dictation/merge-dictation';
import { ArtworkPicker } from './artwork-picker/artwork-picker';
import { MediaPicker } from './media-picker/media-picker';
import { SoundPicker } from './sound-picker/sound-picker';
import { valueOf } from '../../../core/api/resource-value';

type SaveState = 'saved' | 'dirty' | 'saving' | 'error';
type DictatedField = 'frontText' | 'insideMessage' | 'signature';

const SAVE_DELAY_MS = 700;

@Component({
  selector: 'app-designer-page',
  imports: [
    RouterLink,
    MatButtonModule,
    MatFormFieldModule,
    MatIconModule,
    MatInputModule,
    MatProgressSpinnerModule,
    MatSelectModule,
    MatSlideToggleModule,
    CardStage,
    MediaPicker,
    ArtworkPicker,
    SoundPicker,
    TranslocoDirective,
  ],
  templateUrl: './designer-page.html',
  styleUrl: './designer-page.scss',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class DesignerPage {
  readonly cardId = input.required<string>();

  private readonly cardsApi = inject(CardsApi);
  private readonly templatesApi = inject(TemplatesApi);
  private readonly uiLanguage = inject(LanguageStore);
  private readonly router = inject(Router);
  protected readonly dictation = inject(DictationStore);

  protected readonly loaded = resource({
    params: () => ({ id: this.cardId() }),
    loader: ({ params }) => this.cardsApi.get(params.id),
  });
  protected readonly loadedValue = computed(() => valueOf(this.loaded));

  /** The card as the server last returned it (links, status, media). */
  private readonly saved = linkedSignal<Card | undefined>(() => this.loadedValue());

  // The draft: starts from the loaded card, then follows the user's edits.
  protected readonly title = linkedSignal(() => this.loadedValue()?.title ?? '');
  protected readonly frontText = linkedSignal(() => this.loadedValue()?.frontText ?? '');
  protected readonly insideMessage = linkedSignal(() => this.loadedValue()?.insideMessage ?? '');
  protected readonly signature = linkedSignal(() => this.loadedValue()?.signature ?? '');
  protected readonly font = linkedSignal<CardFont>(() => this.loadedValue()?.font ?? 'classic');
  /** The design's default greeting and message, in the card's current language. */
  private readonly defaults = linkedSignal<TemplateConfig | undefined>(
    () => this.saved()?.template.config,
  );
  protected readonly cardLanguage = linkedSignal<AppLanguage>(
    () => this.loadedValue()?.language ?? this.uiLanguage.language(),
  );
  protected readonly frontArt = linkedSignal<FrontArt>(
    () => this.loadedValue()?.frontArt ?? 'tree',
  );
  /** The template's design with the artwork the sender picked, as drawn on the card. */
  protected readonly design = computed<TemplateConfig | null>(() => {
    const card = this.saved();
    return card ? { ...card.template.config, frontArt: this.frontArt() } : null;
  });
  protected readonly effects = linkedSignal<CardEffects>(
    () => this.loadedValue()?.effects ?? { snow: true, sparkles: false },
  );
  protected readonly frontMedia = linkedSignal<MediaRef | null>(
    () => this.loadedValue()?.frontMedia ?? null,
  );
  protected readonly insideMedia = linkedSignal<MediaRef | null>(
    () => this.loadedValue()?.insideMedia ?? null,
  );
  protected readonly music = linkedSignal<MusicTrack | null>(
    () => this.loadedValue()?.music ?? null,
  );
  protected readonly musicVolume = linkedSignal(() => this.loadedValue()?.musicVolume ?? 60);
  protected readonly voiceMedia = linkedSignal<MediaRef | null>(
    () => this.loadedValue()?.voiceMedia ?? null,
  );

  protected readonly open = signal(false);
  protected readonly saveState = signal<SaveState>('saved');
  protected readonly error = signal<string | null>(null);
  protected readonly busy = signal(false);

  protected readonly locked = computed(() => this.saved()?.status === 'ORDERED');
  protected readonly text = computed<CardText>(() => ({
    frontText: this.frontText(),
    insideMessage: this.insideMessage(),
    signature: this.signature(),
    font: this.font(),
    language: this.cardLanguage(),
  }));
  // `label` is a translation key under `font.`.
  protected readonly fonts: { value: CardFont; family: string }[] = [
    { value: 'classic', family: FONT_FAMILIES.classic },
    { value: 'script', family: FONT_FAMILIES.script },
    { value: 'modern', family: FONT_FAMILIES.modern },
    { value: 'playful', family: FONT_FAMILIES.playful },
  ];
  protected readonly languages = LANGUAGES;
  protected readonly limits = { title: 80, frontText: 60, insideMessage: 600, signature: 80 };

  private timer: ReturnType<typeof setTimeout> | null = null;
  private pending: CardUpdate = {};
  private inFlight: Promise<void> | null = null;

  constructor() {
    inject(DestroyRef).onDestroy(() => {
      this.dictation.stop();
      if (this.timer) {
        clearTimeout(this.timer);
        void this.flush();
      }
    });
  }

  // --- edits -----------------------------------------------------------------

  protected edit<K extends keyof CardUpdate>(field: K, value: CardUpdate[K]): void {
    if (this.locked()) return;
    switch (field) {
      case 'title':
        this.title.set(value as string);
        break;
      case 'frontText':
        this.frontText.set(value as string);
        break;
      case 'insideMessage':
        this.insideMessage.set(value as string);
        break;
      case 'signature':
        this.signature.set(value as string);
        break;
      case 'font':
        this.font.set(value as CardFont);
        break;
      case 'frontArt':
        this.frontArt.set((value as FrontArt | null) ?? this.saved()!.template.config.frontArt);
        break;
      case 'effects':
        this.effects.set(value as CardEffects);
        break;
    }
    this.queue({ [field]: value });
  }

  /**
   * Changes the card's language. A greeting or message still at the design's
   * default switches to that design's default in the new language; anything
   * the sender wrote is kept as it is.
   */
  protected async setCardLanguage(language: AppLanguage): Promise<void> {
    const card = this.saved();
    if (!card || this.locked() || language === this.cardLanguage()) return;
    const before = this.defaults() ?? card.template.config;
    this.cardLanguage.set(language);
    this.queue({ language });
    try {
      const after = (await this.templatesApi.get(card.template.id, language)).config;
      if (this.cardLanguage() !== language) return; // switched again meanwhile
      this.defaults.set(after);
      if (this.frontText() === before.defaultFrontText && after.defaultFrontText) {
        this.edit('frontText', after.defaultFrontText);
      }
      if (this.insideMessage() === before.defaultMessage && after.defaultMessage) {
        this.edit('insideMessage', after.defaultMessage);
      }
    } catch {
      // The language is saved either way; the texts just stay as they are.
    }
  }

  /**
   * Speak to type: listens in the card's language and puts each phrase into
   * the field (replacing an empty or default text, otherwise adding to it).
   * Pressing the microphone again stops.
   */
  protected dictate(field: DictatedField): void {
    if (this.locked()) return;
    const config = this.defaults();
    const defaultText =
      field === 'frontText'
        ? config?.defaultFrontText
        : field === 'insideMessage'
          ? config?.defaultMessage
          : null;
    this.open.set(field !== 'frontText');
    this.dictation.toggle(field, this.cardLanguage(), (heard) =>
      this.edit(field, mergeDictation(this[field](), heard, defaultText, this.limits[field])),
    );
  }

  protected listening(field: DictatedField): boolean {
    return this.dictation.active() === field;
  }

  protected dictationProblem(field: DictatedField): string | null {
    const problem = this.dictation.problem();
    return problem?.field === field ? problem.reason : null;
  }

  protected setEffect(name: keyof CardEffects, on: boolean): void {
    this.edit('effects', { ...this.effects(), [name]: on });
  }

  protected setFrontMedia(media: MediaRef | null): void {
    this.frontMedia.set(media);
    if (media) this.open.set(false);
    this.queue({ frontMediaId: media?.id ?? null });
  }

  protected setMusic(music: MusicTrack | null): void {
    this.music.set(music);
    this.queue({ music });
  }

  protected setMusicVolume(volume: number): void {
    this.musicVolume.set(volume);
    this.queue({ musicVolume: volume });
  }

  protected setVoice(media: MediaRef | null): void {
    this.voiceMedia.set(media);
    this.queue({ voiceMediaId: media?.id ?? null });
  }

  protected setInsideMedia(media: MediaRef | null): void {
    this.insideMedia.set(media);
    if (media) this.open.set(true);
    this.queue({ insideMediaId: media?.id ?? null });
  }

  // --- saving ------------------------------------------------------------------

  private queue(changes: CardUpdate): void {
    this.pending = { ...this.pending, ...changes };
    this.saveState.set('dirty');
    if (this.timer) clearTimeout(this.timer);
    this.timer = setTimeout(() => void this.flush(), SAVE_DELAY_MS);
  }

  /** Send whatever is queued; resolves when everything typed so far is saved. */
  protected async flush(): Promise<void> {
    if (this.timer) {
      clearTimeout(this.timer);
      this.timer = null;
    }
    if (this.inFlight) await this.inFlight;
    const card = this.saved();
    const changes = this.pending;
    if (!card || !Object.keys(changes).length) return;
    this.pending = {};
    this.saveState.set('saving');
    this.inFlight = this.cardsApi
      .update(card, changes)
      .then((updated) => {
        this.saved.set(updated);
        this.error.set(null);
        this.saveState.set(Object.keys(this.pending).length ? 'dirty' : 'saved');
      })
      .catch((error) => {
        // Keep the failed changes so the next edit (or "Next") retries them.
        this.pending = { ...changes, ...this.pending };
        this.error.set(errorMessage(error));
        this.saveState.set('error');
      })
      .finally(() => (this.inFlight = null));
    await this.inFlight;
  }

  protected async next(): Promise<void> {
    await this.flush();
    if (this.saveState() === 'error') return;
    await this.router.navigate(['/send', this.cardId()]);
  }

  protected async duplicate(): Promise<void> {
    const card = this.saved();
    if (!card) return;
    this.busy.set(true);
    try {
      const copy = await this.cardsApi.duplicate(card);
      await this.router.navigate(['/design', copy.id]);
    } catch (error) {
      this.error.set(errorMessage(error));
    } finally {
      this.busy.set(false);
    }
  }
}
