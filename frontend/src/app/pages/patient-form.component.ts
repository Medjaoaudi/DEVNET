import { CommonModule } from "@angular/common";
import { Component, OnInit } from "@angular/core";
import { FormBuilder, ReactiveFormsModule, Validators } from "@angular/forms";
import { ActivatedRoute, Router } from "@angular/router";
import Swal from "sweetalert2";
import { PatientService } from "../services/patient.service";

@Component({
  selector: "app-patient-form",
  standalone: true,
  imports: [CommonModule, ReactiveFormsModule],
  template: `
    <section class="card shadow-sm border-0">
      <div class="card-body">
        <h2 class="h4 mb-4">{{ isEdit ? "Modifier" : "Ajouter" }} un patient</h2>
        <form class="row g-3" [formGroup]="form" (ngSubmit)="onSubmit()">
          <div class="col-md-6">
            <label class="form-label">Prenom</label>
            <input class="form-control" formControlName="firstName" placeholder="Prenom" />
          </div>
          <div class="col-md-6">
            <label class="form-label">Nom</label>
            <input class="form-control" formControlName="lastName" placeholder="Nom" />
          </div>
          <div class="col-md-6">
            <label class="form-label">Date de naissance</label>
            <input class="form-control" formControlName="birthDate" type="date" />
          </div>
          <div class="col-md-6">
            <label class="form-label">Telephone</label>
            <input class="form-control" formControlName="phone" placeholder="Telephone" />
          </div>
          <div class="col-md-6">
            <label class="form-label">Email</label>
            <input class="form-control" formControlName="email" placeholder="Email" />
          </div>
          <div class="col-md-6">
            <label class="form-label">Adresse</label>
            <input class="form-control" formControlName="address" placeholder="Adresse" />
          </div>
          <div class="col-12 d-flex justify-content-end">
            <button class="btn btn-primary" type="submit" [disabled]="form.invalid">Enregistrer</button>
          </div>
        </form>
      </div>
    </section>
  `,
})
export class PatientFormComponent implements OnInit {
  isEdit = false;
  patientId = "";

  form = this.fb.group({
    firstName: ["", Validators.required],
    lastName: ["", Validators.required],
    birthDate: ["", Validators.required],
    phone: ["", Validators.required],
    email: [""],
    address: [""],
  });

  constructor(
    private readonly fb: FormBuilder,
    private readonly route: ActivatedRoute,
    private readonly router: Router,
    private readonly patientService: PatientService
  ) {}

  ngOnInit(): void {
    const id = this.route.snapshot.paramMap.get("id");
    if (!id) return;

    this.isEdit = true;
    this.patientId = id;
    this.patientService.getById(id).subscribe({
      next: (patient) => this.form.patchValue(patient),
    });
  }

  onSubmit(): void {
    if (this.form.invalid) return;
    const raw = this.form.getRawValue();
    const payload = {
      firstName: raw.firstName ?? "",
      lastName: raw.lastName ?? "",
      birthDate: raw.birthDate ?? "",
      phone: raw.phone ?? "",
      email: raw.email ?? "",
      address: raw.address ?? "",
    };

    const request = this.isEdit
      ? this.patientService.update(this.patientId, payload)
      : this.patientService.create(payload);

    request.subscribe({
      next: () => {
        Swal.fire("Succes", "Patient enregistre avec succes.", "success");
        this.router.navigateByUrl("/patients");
      },
      error: () => Swal.fire("Erreur", "Impossible d'enregistrer le patient.", "error"),
    });
  }
}
