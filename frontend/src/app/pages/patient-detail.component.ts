import { CommonModule } from "@angular/common";
import { Component, OnInit } from "@angular/core";
import { ActivatedRoute, RouterLink } from "@angular/router";
import { Patient } from "../models/patient.model";
import { PatientService } from "../services/patient.service";
import { RendezVous } from "../models/rendezvous.model";
import { RendezVousService } from "../services/rendezvous.service";
import Swal from "sweetalert2";

@Component({
  selector: "app-patient-detail",
  standalone: true,
  imports: [CommonModule, RouterLink],
  template: `
    <section *ngIf="patient" class="card shadow-sm border-0">
      <div class="card-body">
        <div class="d-flex justify-content-between align-items-start mb-3">
          <h2 class="h4 mb-0">{{ patient.firstName }} {{ patient.lastName }}</h2>
          <span class="badge text-bg-primary">Patient</span>
        </div>
        <div class="text-center mb-3">
          <img
            [src]="photoPreview()"
            alt="patient photo"
            class="rounded border"
            width="130"
            height="130"
            style="object-fit: cover;"
          />
          <input class="form-control mt-2" type="file" (change)="onPhotoSelected($event)" />
        </div>
        <div class="row g-3 mb-3">
          <div class="col-md-6">
            <div class="text-muted small">Date naissance</div>
            <div>{{ patient.birthDate | date }}</div>
          </div>
          <div class="col-md-6">
            <div class="text-muted small">Telephone</div>
            <div>{{ patient.phone }}</div>
          </div>
          <div class="col-md-6">
            <div class="text-muted small">Email</div>
            <div>{{ patient.email || "-" }}</div>
          </div>
          <div class="col-md-6">
            <div class="text-muted small">Adresse</div>
            <div>{{ patient.address || "-" }}</div>
          </div>
        </div>
        <div class="d-flex gap-2 justify-content-end">
          <a class="btn btn-outline-primary" [routerLink]="['/patients/edit', patient._id]">Modifier</a>
          <button class="btn btn-outline-danger" (click)="deletePatient()">Supprimer</button>
        </div>
      </div>
    </section>

    <section class="card shadow-sm border-0 mt-3">
      <div class="card-body">
        <h3 class="h5 mb-3">Historique des rendez-vous</h3>
        <div class="table-responsive">
          <table class="table table-sm table-striped">
            <thead>
              <tr>
                <th>Date</th>
                <th>Medecin</th>
                <th>Motif</th>
                <th>Statut</th>
              </tr>
            </thead>
            <tbody>
              <tr *ngFor="let item of history">
                <td>{{ item.dateTime | date: "short" }}</td>
                <td>{{ item.doctorName }}</td>
                <td>{{ item.reason }}</td>
                <td>{{ item.status }}</td>
              </tr>
              <tr *ngIf="history.length === 0">
                <td colspan="4" class="text-muted text-center">Aucun historique.</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </section>
  `,
})
export class PatientDetailComponent implements OnInit {
  patient?: Patient;
  history: RendezVous[] = [];
  private readonly apiBase = "http://localhost:5000";

  constructor(
    private readonly route: ActivatedRoute,
    private readonly patientService: PatientService,
    private readonly rendezVousService: RendezVousService
  ) {}

  ngOnInit(): void {
    const id = this.route.snapshot.paramMap.get("id");
    if (!id) return;

    this.patientService.getById(id).subscribe({
      next: (patient) => {
        this.patient = patient;
        this.loadHistory(id);
      },
    });
  }

  deletePatient(): void {
    if (!this.patient?._id) return;
    Swal.fire({
      title: "Supprimer ce patient ?",
      icon: "warning",
      showCancelButton: true,
      confirmButtonText: "Oui, supprimer",
    }).then((result) => {
      if (!result.isConfirmed || !this.patient?._id) return;
      this.patientService.delete(this.patient._id).subscribe({
        next: () => {
          Swal.fire("Supprime", "Patient supprime avec succes.", "success");
          window.history.back();
        },
      });
    });
  }

  onPhotoSelected(event: Event): void {
    const input = event.target as HTMLInputElement;
    const file = input.files?.[0];
    if (!file || !this.patient?._id) return;

    this.patientService.uploadPhoto(this.patient._id, file).subscribe({
      next: (updated) => {
        this.patient = updated;
        Swal.fire("Succes", "Photo patient mise a jour.", "success");
      },
      error: () => Swal.fire("Erreur", "Impossible d'envoyer la photo.", "error"),
    });
  }

  photoPreview(): string {
    if (!this.patient?.photoUrl) return "https://placehold.co/130x130?text=Photo";
    return `${this.apiBase}${this.patient.photoUrl}`;
  }

  private loadHistory(patientId: string): void {
    this.rendezVousService.getHistoryByPatient(patientId).subscribe({
      next: (items) => (this.history = items),
    });
  }
}
