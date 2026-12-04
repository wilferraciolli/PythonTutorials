import { FrontArt } from '../../core/api/models';
import { FRONT_ART_KEYS, wrapText } from './card-art';

describe('card art', () => {
  it('can draw every artwork the API offers', () => {
    const offered: FrontArt[] = [
      'tree',
      'snowman',
      'bauble',
      'reindeer',
      'star',
      'wreath',
      'gift',
      'cabin',
      'fireworks',
      'champagne',
      'clock',
      'balloons',
      'grumpy_cloud',
      'raccoon',
      'naughty_list',
      'socks',
      'resolutions',
      'sleepy_moon',
    ];
    expect([...FRONT_ART_KEYS].sort()).toEqual([...offered].sort());
  });

  it('wraps text to the width and keeps blank lines', () => {
    // A fake canvas where every character is 10px wide.
    const ctx = {
      measureText: (text: string) => ({ width: text.length * 10 }),
    } as CanvasRenderingContext2D;
    expect(wrapText(ctx, 'Merry Christmas to you all', 120)).toEqual([
      'Merry',
      'Christmas to',
      'you all',
    ]);
    expect(wrapText(ctx, 'Hi\n\nBye', 120)).toEqual(['Hi', '', 'Bye']);
    // A word longer than the line still goes on a line of its own.
    expect(wrapText(ctx, 'Supercalifragilistic', 50)).toEqual(['Supercalifragilistic']);
  });
});
