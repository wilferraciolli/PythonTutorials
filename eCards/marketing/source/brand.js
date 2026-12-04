// Everything the marketing pieces say about eCards, in one place.
// Change these, then rebuild: node marketing/source/build.cjs
window.BRAND = {
  name: 'eCards',
  // TODO: your real web address, before posting anything.
  siteUrl: 'www.your-ecards-site.com',
  tagline: 'Christmas cards that open in 3D',
  priceFrom: { gbp: '£1.99', eur: '€2.29' },
  priceTo: { gbp: '£3.49', eur: '€3.99' },
  handle: '@ecards', // TODO: your social handle
  colors: {
    red: '#b3121f',
    redDark: '#7a0c1b',
    green: '#0f5132',
    gold: '#f4c542',
    cream: '#fbf6ee',
    night: '#0b1a2e',
  },
  // The 8 Christmas designs, as the app draws them (same config as the API's seed data).
  designs: {
    'o-christmas-tree': {
      gbp: '£2.49', eur: '€2.99', premium: false, occasion: 'CHRISTMAS',
      name: 'O Christmas Tree',
      palette: { cover: '#0f5132', coverText: '#fdf6e3', inside: '#fffaf0', insideText: '#22301f', accent: '#f4c542', sky: '#0a1f17' },
      frontArt: 'tree', scene: 'snowfall', font: 'classic', defaultFrontText: 'Merry Christmas',
    },
    'jolly-snowman': {
      gbp: '£1.99', eur: '€2.29', premium: false, occasion: 'CHRISTMAS',
      name: 'Jolly Snowman',
      palette: { cover: '#1d4e89', coverText: '#ffffff', inside: '#f4f9ff', insideText: '#16324f', accent: '#ff7b54', sky: '#0c2340' },
      frontArt: 'snowman', scene: 'snowfall', font: 'playful', defaultFrontText: 'Have a Cool Yule!',
    },
    'golden-bauble': {
      gbp: '£3.49', eur: '€3.99', premium: true, occasion: 'CHRISTMAS',
      name: 'Golden Bauble',
      palette: { cover: '#7a0c1b', coverText: '#f8e7b0', inside: '#fff8ec', insideText: '#4a0a12', accent: '#e9c46a', sky: '#2a0509' },
      frontArt: 'bauble', scene: 'sparkles', font: 'script', defaultFrontText: "Season's Greetings",
    },
    'reindeer-night': {
      gbp: '£2.49', eur: '€2.99', premium: false, occasion: 'CHRISTMAS',
      name: 'Reindeer Night',
      palette: { cover: '#0b1a2e', coverText: '#f1f5ff', inside: '#f7f9ff', insideText: '#13233d', accent: '#c9a227', sky: '#050d18' },
      frontArt: 'reindeer', scene: 'starry', font: 'modern', defaultFrontText: 'Happy Holidays',
    },
    'star-of-wonder': {
      gbp: '£3.49', eur: '€3.99', premium: true, occasion: 'CHRISTMAS',
      name: 'Star of Wonder',
      palette: { cover: '#1b1340', coverText: '#fff4d6', inside: '#fbf8ff', insideText: '#24184f', accent: '#ffd166', sky: '#0d0922' },
      frontArt: 'star', scene: 'starry', font: 'classic', defaultFrontText: 'Joy to the World',
    },
    'festive-wreath': {
      gbp: '£2.49', eur: '€2.99', premium: false, occasion: 'CHRISTMAS',
      name: 'Festive Wreath',
      palette: { cover: '#f6efe4', coverText: '#7a1020', inside: '#fffdf8', insideText: '#3b2a1a', accent: '#2d6a4f', sky: '#1f3b2c' },
      frontArt: 'wreath', scene: 'snowfall', font: 'script', defaultFrontText: 'Merry & Bright',
    },
    'under-the-tree': {
      gbp: '£1.99', eur: '€2.29', premium: false, occasion: 'CHRISTMAS',
      name: 'Under the Tree',
      palette: { cover: '#b3121f', coverText: '#ffffff', inside: '#fff7f5', insideText: '#5a0a10', accent: '#ffd23f', sky: '#3a0409' },
      frontArt: 'gift', scene: 'sparkles', font: 'playful', defaultFrontText: 'Ho Ho Ho!',
    },
    'northern-lights': {
      gbp: '£3.49', eur: '€3.99', premium: true, occasion: 'CHRISTMAS',
      name: 'Northern Lights',
      palette: { cover: '#06283d', coverText: '#e8fff6', inside: '#f5fffb', insideText: '#0b3a4f', accent: '#5ce1b5', sky: '#021520' },
      frontArt: 'cabin', scene: 'aurora', font: 'modern', defaultFrontText: 'Winter Wishes',
    },
    // Happy New Year (same config as the API's migration 007)
    'midnight-fireworks': {
      gbp: '£2.49', eur: '€2.99', premium: false, occasion: 'NEW_YEAR',
      name: 'Midnight Fireworks',
      palette: { cover: '#0b1033', coverText: '#fff4d6', inside: '#fbfaff', insideText: '#1a1f4d', accent: '#ffcf4a', sky: '#04061a' },
      frontArt: 'fireworks', scene: 'starry', font: 'modern', defaultFrontText: 'Happy New Year!',
    },
    'champagne-toast': {
      gbp: '£3.49', eur: '€3.99', premium: true, occasion: 'NEW_YEAR',
      name: 'Champagne Toast',
      palette: { cover: '#1a1410', coverText: '#f5dfa3', inside: '#fffaf0', insideText: '#3a2a12', accent: '#d4a94a', sky: '#0c0905' },
      frontArt: 'champagne', scene: 'sparkles', font: 'script', defaultFrontText: 'Cheers to the New Year',
    },
    'stroke-of-midnight': {
      gbp: '£2.49', eur: '€2.99', premium: false, occasion: 'NEW_YEAR',
      name: 'Stroke of Midnight',
      palette: { cover: '#14213d', coverText: '#f8f1e3', inside: '#fbf9f4', insideText: '#14213d', accent: '#e5b84b', sky: '#070d1c' },
      frontArt: 'clock', scene: 'starry', font: 'classic', defaultFrontText: 'Happy New Year',
    },
    'party-balloons': {
      gbp: '£1.99', eur: '€2.29', premium: false, occasion: 'NEW_YEAR',
      name: 'Party Balloons',
      palette: { cover: '#5b2a86', coverText: '#ffffff', inside: '#fff8ff', insideText: '#3d1a5c', accent: '#ffd23f', sky: '#2a0f45' },
      frontArt: 'balloons', scene: 'sparkles', font: 'playful', defaultFrontText: 'Hello, New Year!',
    },
    // Banter: cheeky, rude-but-loving (same config as the API's migration 009).
    'bah-humbug': {
      gbp: '£1.99', eur: '€2.29', premium: false, occasion: 'CHRISTMAS',
      name: 'Bah Humbug',
      palette: { cover: '#2f3a4a', coverText: '#f2f5f9', inside: '#f6f8fb', insideText: '#26303d', accent: '#e23b3b', sky: '#141b26' },
      frontArt: 'grumpy_cloud', scene: 'snowfall', font: 'playful', defaultFrontText: 'Bah Humbug.',
    },
    'festive-menace': {
      gbp: '£2.49', eur: '€2.99', premium: false, occasion: 'CHRISTMAS',
      name: 'Festive Menace',
      palette: { cover: '#1f4d3a', coverText: '#fff7e6', inside: '#fffaf0', insideText: '#1f3328', accent: '#f2b632', sky: '#0d2219' },
      frontArt: 'raccoon', scene: 'snowfall', font: 'playful', defaultFrontText: 'Merry Christmas, you festive menace.',
    },
    'naughty-list': {
      gbp: '£1.99', eur: '€2.29', premium: false, occasion: 'CHRISTMAS',
      name: 'Naughty List',
      palette: { cover: '#8e1b24', coverText: '#fff4e0', inside: '#fffaf2', insideText: '#4a1015', accent: '#ffd166', sky: '#3f0a10' },
      frontArt: 'naughty_list', scene: 'sparkles', font: 'modern', defaultFrontText: 'Checked it twice. Still naughty.',
    },
    'socks-again': {
      gbp: '£1.99', eur: '€2.29', premium: false, occasion: 'CHRISTMAS',
      name: 'Socks Again',
      palette: { cover: '#3b2a5c', coverText: '#fff8f0', inside: '#fbf8ff', insideText: '#2c2045', accent: '#ff8a5b', sky: '#1b1230' },
      frontArt: 'socks', scene: 'snowfall', font: 'playful', defaultFrontText: 'Got you socks. Again.',
    },
    'same-you': {
      gbp: '£1.99', eur: '€2.29', premium: false, occasion: 'NEW_YEAR',
      name: 'Same You',
      palette: { cover: '#0f4c5c', coverText: '#fdf6e3', inside: '#f8fbfb', insideText: '#123a44', accent: '#ffb703', sky: '#06242c' },
      frontArt: 'resolutions', scene: 'sparkles', font: 'modern', defaultFrontText: 'New year, same you. Thank goodness.',
    },
    'party-animal': {
      gbp: '£1.99', eur: '€2.29', premium: false, occasion: 'NEW_YEAR',
      name: 'Party Animal',
      palette: { cover: '#1d1b4f', coverText: '#fff6d8', inside: '#fbfaff', insideText: '#24215c', accent: '#ff6fb5', sky: '#0b0a26' },
      frontArt: 'sleepy_moon', scene: 'starry', font: 'playful', defaultFrontText: 'Happy New Year. Wake me at midnight.',
    },
  },
};
