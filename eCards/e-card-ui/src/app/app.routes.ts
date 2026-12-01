import { Routes } from '@angular/router';
import { authGuard } from '@wiltech-labs/ngx-auth';

// Everything except /admin works for guests: the API keys their cards to
// the browser's guest token (see core/guest).
export const routes: Routes = [
  {
    path: '',
    title: 'eCards · 3D animated Christmas cards',
    loadComponent: () => import('./features/home/home-page/home-page').then((m) => m.HomePage),
  },
  {
    path: 'cards',
    title: 'Choose a card · eCards',
    loadComponent: () =>
      import('./features/gallery/gallery-page/gallery-page').then((m) => m.GalleryPage),
  },
  {
    path: 'templates/:templateId',
    title: 'Card preview · eCards',
    loadComponent: () =>
      import('./features/gallery/template-page/template-page').then((m) => m.TemplatePage),
  },
  {
    path: 'design/:cardId',
    title: 'Design your card · eCards',
    loadComponent: () =>
      import('./features/designer/designer-page/designer-page').then((m) => m.DesignerPage),
  },
  {
    path: 'send/:cardId',
    title: 'Send your card · eCards',
    loadComponent: () => import('./features/send/send-page/send-page').then((m) => m.SendPage),
  },
  {
    path: 'orders/:orderId',
    title: 'Your order · eCards',
    loadComponent: () => import('./features/orders/order-page/order-page').then((m) => m.OrderPage),
  },
  {
    path: 'my-cards',
    title: 'My cards · eCards',
    loadComponent: () =>
      import('./features/my-cards/my-cards-page/my-cards-page').then((m) => m.MyCardsPage),
  },
  {
    path: 'c/:token',
    title: "You've got a card! · eCards",
    loadComponent: () =>
      import('./features/viewer/viewer-page/viewer-page').then((m) => m.ViewerPage),
  },
  {
    path: 'admin',
    title: 'Admin · eCards',
    canActivate: [authGuard],
    loadComponent: () => import('./features/admin/admin-page/admin-page').then((m) => m.AdminPage),
  },
  { path: '**', redirectTo: '' },
];
