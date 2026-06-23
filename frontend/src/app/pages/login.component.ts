import { CommonModule } from "@angular/common";
import { Component } from "@angular/core";
import { FormBuilder, ReactiveFormsModule, Validators } from "@angular/forms";
import { Router } from "@angular/router";
import Swal from "sweetalert2";
import { AuthService } from "../services/auth.service";

@Component({
  selector: "app-login",
  standalone: true,
  imports: [CommonModule, ReactiveFormsModule],
  template: `
    <section class="card shadow-sm border-0 mx-auto mt-5" style="max-width: 420px;">
      <div class="card-body p-4">
        <h2 class="h4 mb-4 text-center">Connexion</h2>
        <form [formGroup]="form" (ngSubmit)="onSubmit()">
          <div class="mb-3">
            <label class="form-label">Nom d'utilisateur</label>
            <input class="form-control" formControlName="username" />
          </div>
          <div class="mb-4">
            <label class="form-label">Mot de passe</label>
            <input class="form-control" type="password" formControlName="password" />
          </div>
          <button class="btn btn-primary w-100" type="submit" [disabled]="form.invalid">
            Se connecter
          </button>
        </form>
      </div>
    </section>
  `,
})
export class LoginComponent {
  form = this.fb.group({
    username: ["", Validators.required],
    password: ["", Validators.required],
  });

  constructor(
    private readonly fb: FormBuilder,
    private readonly authService: AuthService,
    private readonly router: Router
  ) {}

  onSubmit(): void {
    if (this.form.invalid) return;
    const { username, password } = this.form.getRawValue();
    this.authService.login(username || "", password || "").subscribe({
      next: () => this.router.navigateByUrl("/patients"),
      error: () => {
        Swal.fire("Erreur", "Identifiants invalides.", "error");
      },
    });
  }
}
