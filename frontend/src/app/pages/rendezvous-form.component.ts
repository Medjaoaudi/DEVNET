import { CommonModule } from "@angular/common";
import { Component, OnInit } from "@angular/core";
import { FormBuilder, ReactiveFormsModule, Validators } from "@angular/forms";
import { Router, RouterLink } from "@angular/router";
import Swal from "sweetalert2";
import { Patient } from "../models/patient.model";
import { AuthService } from "../services/auth.service";
import { PatientService } from "../services/patient.service";
import { RendezVousService } from "../services/rendezvous.service";
import { HolidayService } from "../services/holiday.service";

@Component({
  selector: "app-rendezvous-form",
  standalone: true,
  imports: [CommonModule, ReactiveFormsModule, RouterLink],
  template: `
    <section class="card shadow-sm border-0">
      <div class="card-body">
        <h2 class="h4 mb-4">Nouveau rendez-vous</h2>
        <div *ngIf="authService.getRole() !== 'secretaire'" class="alert alert-warning">
          Secretaire uniquement: le medecin peut modifier seulement le statut depuis la liste.
          <a routerLink="/rendezvous" class="ms-2">Retour</a>
        </div>
        <form class="row g-3" [formGroup]="form" (ngSubmit)="onSubmit()">
          <div class="col-12">
            <label class="form-label">Patient</label>
            <select class="form-select" formControlName="patientId">
              <option value="">Choisir un patient</option>
              <option *ngFor="let patient of patients" [value]="patient._id">
                {{ patient.firstName }} {{ patient.lastName }}
              </option>
            </select>
          </div>
          <div class="col-md-6">
            <label class="form-label">Nom medecin</label>
            <input class="form-control" formControlName="doctorName" placeholder="Nom medecin" />
          </div>
          <div class="col-md-6">
            <label class="form-label">Date et heure</label>
            <input class="form-control" formControlName="dateTime" type="datetime-local" />
          </div>
          <div class="col-12" *ngIf="holidayWarning">
            <div class="alert alert-warning mb-0 py-2">
              Jour ferie : <strong>{{ holidayWarning }}</strong> (source : API gouvernementale)
            </div>
          </div>
          <div class="col-12">
            <label class="form-label">Motif</label>
            <input class="form-control" formControlName="reason" placeholder="Motif" />
          </div>
          <div class="col-12 d-flex justify-content-end">
            <button
              class="btn btn-primary"
              type="submit"
              [disabled]="form.invalid || authService.getRole() !== 'secretaire'"
            >
              Enregistrer
            </button>
          </div>
        </form>
      </div>
    </section>
  `,
})
export class RendezVousFormComponent implements OnInit {
  patients: Patient[] = [];
  holidayWarning: string | null = null;

  form = this.fb.group({
    patientId: ["", Validators.required],
    doctorName: ["", Validators.required],
    dateTime: ["", Validators.required],
    reason: ["", Validators.required],
    status: ["planifie"],
  });

  constructor(
    private readonly fb: FormBuilder,
    private readonly router: Router,
    public readonly authService: AuthService,
    private readonly patientService: PatientService,
    private readonly rendezVousService: RendezVousService,
    private readonly holidayService: HolidayService
  ) {}

  ngOnInit(): void {
    if (this.authService.getRole() !== "secretaire") {
      return;
    }
    this.patientService.getAll().subscribe({
      next: (patients) => (this.patients = patients),
    });
    this.form.get("dateTime")?.valueChanges.subscribe((value) => {
      this.checkSelectedHoliday(value);
    });
  }

  private checkSelectedHoliday(value: string | null | undefined): void {
    if (!value) {
      this.holidayWarning = null;
      return;
    }
    const date = value.slice(0, 10);
    this.holidayService.checkHoliday(date).subscribe({
      next: (result) => {
        this.holidayWarning = result.isHoliday ? result.name : null;
      },
      error: () => {
        this.holidayWarning = null;
      },
    });
  }

  onSubmit(): void {
    if (this.authService.getRole() !== "secretaire") {
      Swal.fire("Non autorise", "Le medecin peut modifier seulement le statut.", "error");
      return;
    }
    if (this.form.invalid) return;
    const raw = this.form.getRawValue();
    const payload = {
      patientId: raw.patientId ?? "",
      doctorName: raw.doctorName ?? "",
      dateTime: raw.dateTime ?? "",
      reason: raw.reason ?? "",
      status: (raw.status ?? "planifie") as "planifie",
    };

    this.rendezVousService.create(payload).subscribe({
      next: () => {
        Swal.fire("Succes", "Rendez-vous enregistre.", "success");
        this.router.navigateByUrl("/rendezvous");
      },
      error: () => Swal.fire("Erreur", "Impossible d'enregistrer le rendez-vous.", "error"),
    });
  }
}
