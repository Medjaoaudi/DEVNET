import { CommonModule } from "@angular/common";
import { Component, OnInit } from "@angular/core";
import { FormsModule } from "@angular/forms";
import { RouterLink } from "@angular/router";
import { Patient } from "../models/patient.model";
import { PatientService } from "../services/patient.service";

@Component({
  selector: "app-patient-list",
  standalone: true,
  imports: [CommonModule, FormsModule, RouterLink],
  template: `
    <section class="card shadow-sm border-0">
      <div class="card-body">
        <div class="d-flex flex-wrap gap-2 justify-content-between align-items-center mb-3">
          <h2 class="h4 mb-0">Patients</h2>
          <a class="btn btn-primary" routerLink="/patients/new">Ajouter patient</a>
        </div>

        <div class="row g-2 mb-3">
          <div class="col-md-9">
            <input
              class="form-control"
              [(ngModel)]="search"
              placeholder="Recherche patient par nom ou prenom..."
            />
          </div>
          <div class="col-md-3 d-grid">
            <button class="btn btn-outline-primary" (click)="loadPatients()">Rechercher</button>
          </div>
        </div>

        <div class="table-responsive">
          <table class="table table-hover align-middle">
            <thead class="table-light">
              <tr>
                <th>Nom complet</th>
                <th>Date de naissance</th>
                <th>Telephone</th>
                <th class="text-end">Actions</th>
              </tr>
            </thead>
            <tbody>
              <tr *ngFor="let patient of patients">
                <td>{{ patient.firstName }} {{ patient.lastName }}</td>
                <td>{{ patient.birthDate | date: "mediumDate" }}</td>
                <td>{{ patient.phone }}</td>
                <td class="text-end">
                  <a class="btn btn-sm btn-outline-secondary" [routerLink]="['/patients', patient._id]">
                    Detail
                  </a>
                </td>
              </tr>
              <tr *ngIf="patients.length === 0">
                <td colspan="4" class="text-center text-muted py-4">Aucun patient trouve.</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </section>
  `,
})
export class PatientListComponent implements OnInit {
  patients: Patient[] = [];
  search = "";

  constructor(private readonly patientService: PatientService) {}

  ngOnInit(): void {
    this.loadPatients();
  }

  loadPatients(): void {
    this.patientService.getAll(this.search).subscribe({
      next: (patients) => (this.patients = patients),
    });
  }
}
