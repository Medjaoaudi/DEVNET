import { Routes } from '@angular/router';
import { authGuard } from './guards/auth.guard';
import { LoginComponent } from './pages/login.component';
import { PatientDetailComponent } from './pages/patient-detail.component';
import { PatientFormComponent } from './pages/patient-form.component';
import { PatientListComponent } from './pages/patient-list.component';
import { RendezVousFormComponent } from './pages/rendezvous-form.component';
import { RendezVousListComponent } from './pages/rendezvous-list.component';

export const routes: Routes = [
  { path: '', pathMatch: 'full', redirectTo: 'login' },
  { path: 'login', component: LoginComponent },
  { path: 'patients', component: PatientListComponent, canActivate: [authGuard] },
  { path: 'patients/new', component: PatientFormComponent, canActivate: [authGuard] },
  { path: 'patients/edit/:id', component: PatientFormComponent, canActivate: [authGuard] },
  { path: 'patients/:id', component: PatientDetailComponent, canActivate: [authGuard] },
  { path: 'rendezvous', component: RendezVousListComponent, canActivate: [authGuard] },
  { path: 'rendezvous/new', component: RendezVousFormComponent, canActivate: [authGuard] },
  { path: '**', redirectTo: 'login' },
];
