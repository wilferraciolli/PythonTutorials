import { TestBed } from '@angular/core/testing';

import { FrontArt, TemplateConfig } from '../../../../core/api/models';
import { ArtworkPicker } from './artwork-picker';

const DESIGN: TemplateConfig = {
  palette: {
    cover: '#0f5132',
    coverText: '#fff',
    inside: '#fff',
    insideText: '#000',
    accent: '#f4c542',
    sky: '#000',
  },
  frontArt: 'wreath',
  scene: 'snowfall',
  font: 'classic',
};

describe('ArtworkPicker', () => {
  function create() {
    // The thumbnails paint on canvases, which jsdom can't; the choosing logic is what's tested.
    TestBed.overrideComponent(ArtworkPicker, { set: { imports: [], template: '' } });
    const fixture = TestBed.createComponent(ArtworkPicker);
    fixture.componentRef.setInput('design', DESIGN);
    fixture.componentRef.setInput('selected', 'wreath');
    const picker = fixture.componentInstance as unknown as {
      options: () => { value: FrontArt; occasion: string; own: boolean; design: TemplateConfig }[];
      pick(art: FrontArt): void;
    };
    const chosen: (FrontArt | null)[] = [];
    fixture.componentInstance.choose.subscribe((art) => chosen.push(art));
    return { fixture, picker, chosen };
  }

  it('offers all eighteen artworks, the card’s own occasion first, and marks the template’s own', () => {
    const { picker } = create();
    const options = picker.options();
    expect(options).toHaveLength(18);
    expect(options.slice(0, 12).every((option) => option.occasion === 'CHRISTMAS')).toBe(true);
    expect(options.filter((option) => option.own).map((option) => option.value)).toEqual([
      'wreath',
    ]);
    expect(options.find((option) => option.value === 'cabin')!.design.frontArt).toBe('cabin');
  });

  it('sends the artwork picked, and null for going back to the original', () => {
    const { picker, chosen } = create();
    picker.pick('snowman');
    picker.pick('wreath');
    expect(chosen).toEqual(['snowman', null]);
  });

  it('does nothing while disabled', () => {
    const { fixture, picker, chosen } = create();
    fixture.componentRef.setInput('disabled', true);
    picker.pick('star');
    expect(chosen).toEqual([]);
  });
});
