import { CommonModule } from "@angular/common";
import { Component, OnInit } from "@angular/core";
import { FormsModule } from "@angular/forms";
import { RouterLink } from "@angular/router";
import { RendezVousService } from "../services/rendezvous.service";
import { HolidayService } from "../services/holiday.service";
import { RendezVous } from "../models/rendezvous.model";
import { Patient } from "../models/patient.model";
import { AuthService } from "../services/auth.service";
import Swal from "sweetalert2";

@Component({
  selector: "app-rendezvous-list",
  standalone: true,
  imports: [CommonModule, FormsModule, RouterLink],
  template: `
    <section class="card shadow-sm border-0">
      <div class="card-body">
        <div class="d-flex flex-wrap gap-2 justify-content-between align-items-center mb-3">
          <h2 class="h4 mb-0">Rendez-vous</h2>
          <a
            *ngIf="authService.getRole() === 'secretaire'"
            class="btn btn-primary"
            routerLink="/rendezvous/new"
          >
            Prendre un rendez-vous
          </a>
        </div>

        <div class="row g-2 mb-3">
          <div class="col-md-3">
            <input class="form-control" type="date" [(ngModel)]="dateFilter" />
          </div>
          <div class="col-md-3">
            <input class="form-control" placeholder="Filtre medecin" [(ngModel)]="doctorFilter" />
          </div>
          <div class="col-md-2">
            <select class="form-select" [(ngModel)]="statusFilter">
              <option value="">Tous statuts</option>
              <option value="planifie">Planifie</option>
              <option value="confirme">Confirme</option>
              <option value="termine">Termine</option>
              <option value="annule">Annule</option>
            </select>
          </div>
          <div class="col-md-2">
            <input class="form-control" type="date" [(ngModel)]="startDate" />
          </div>
          <div class="col-md-2">
            <input class="form-control" type="date" [(ngModel)]="endDate" />
          </div>
        </div>
        <div class="row g-2 mb-3">
          <div class="col-md-3 d-grid">
            <button class="btn btn-outline-primary" (click)="loadRendezVous()">Filtrer</button>
          </div>
        </div>

        <div class="table-responsive">
          <table class="table table-hover align-middle">
            <thead class="table-light">
              <tr>
                <th>Date</th>
                <th>Patient</th>
                <th>Medecin</th>
                <th>Statut</th>
              </tr>
            </thead>
            <tbody>
              <tr *ngFor="let item of rendezVous">
                <td><strong>{{ item.dateTime | date: "short" }}</strong></td>
                <td>{{ getPatientName(item.patientId) }}</td>
                <td>{{ item.doctorName }}</td>
                <td>
                  <ng-container *ngIf="authService.getRole() === 'medecin'; else readonlyStatus">
                    <select
                      class="form-select form-select-sm"
                      [ngModel]="item.status"
                      (ngModelChange)="changeStatus(item, $event)"
                    >
                      <option value="planifie">planifie</option>
                      <option value="confirme">confirme</option>
                      <option value="termine">termine</option>
                      <option value="annule">annule</option>
                    </select>
                  </ng-container>
                  <ng-template #readonlyStatus>
                    <span class="badge text-bg-secondary">{{ item.status }}</span>
                  </ng-template>
                </td>
              </tr>
              <tr *ngIf="rendezVous.length === 0">
                <td colspan="4" class="text-center text-muted py-4">Aucun rendez-vous trouve.</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </section>

    <section class="card shadow-sm border-0 mt-3">
      <div class="card-body">
        <div class="d-flex justify-content-between align-items-center mb-3">
          <button class="btn btn-sm btn-outline-secondary" (click)="prevMonth()">Mois precedent</button>
          <h3 class="h6 mb-0 text-capitalize">{{ monthLabel() }}</h3>
          <button class="btn btn-sm btn-outline-secondary" (click)="nextMonth()">Mois suivant</button>
        </div>
        <div class="row g-2">
          <div class="col-6 col-md-3 col-lg-2" *ngFor="let cell of calendarCells">
            <div
              class="border rounded p-2 text-center"
              [class.bg-warning-subtle]="cell.isHoliday"
              [class.bg-light]="!cell.isHoliday"
            >
              <div class="small fw-semibold">{{ cell.date | date: "dd/MM" }}</div>
              <div *ngIf="cell.isHoliday" class="small text-warning-emphasis mb-1">
                {{ cell.holidayName }}
              </div>
              <span class="badge" [class.text-bg-warning]="cell.isHoliday" [class.text-bg-primary]="!cell.isHoliday">
                {{ cell.count }} rdv
              </span>
            </div>
          </div>
        </div>
      </div>
    </section>
  `,
})
export class RendezVousListComponent implements OnInit {
  rendezVous: RendezVous[] = [];
  dateFilter = "";
  doctorFilter = "";
  statusFilter = "";
  startDate = "";
  endDate = "";
  calendarMonth = new Date();
  calendarCells: Array<{ date: Date; count: number; isHoliday: boolean; holidayName: string | null }> = [];
  private holidays: Record<string, string> = {};

  constructor(
    private readonly rendezVousService: RendezVousService,
    private readonly holidayService: HolidayService,
    public readonly authService: AuthService
  ) {}

  ngOnInit(): void {
    this.loadHolidaysForMonth();
    this.loadRendezVous();
  }

  loadRendezVous(): void {
    this.rendezVousService
      .getAll({
        date: this.dateFilter,
        doctor: this.doctorFilter,
        status: this.statusFilter,
        startDate: this.startDate,
        endDate: this.endDate,
      })
      .subscribe({
      next: (items) => {
        this.rendezVous = items;
        this.buildCalendar();
      },
    });
  }

  getPatientName(patientId: string | Patient): string {
    if (typeof patientId === "string") return patientId;
    return `${patientId.firstName} ${patientId.lastName}`;
  }

  changeStatus(item: RendezVous, status: "planifie" | "confirme" | "termine" | "annule"): void {
    if (!item._id) return;
    this.rendezVousService.updateStatus(item._id, status).subscribe({
      next: () => {
        item.status = status;
        Swal.fire("Succes", "Statut du rendez-vous mis a jour.", "success");
      },
      error: () => Swal.fire("Erreur", "Mise a jour du statut impossible.", "error"),
    });
  }

  prevMonth(): void {
    this.calendarMonth = new Date(
      this.calendarMonth.getFullYear(),
      this.calendarMonth.getMonth() - 1,
      1
    );
    this.loadHolidaysForMonth();
  }

  nextMonth(): void {
    this.calendarMonth = new Date(
      this.calendarMonth.getFullYear(),
      this.calendarMonth.getMonth() + 1,
      1
    );
    this.loadHolidaysForMonth();
  }

  private loadHolidaysForMonth(): void {
    const year = this.calendarMonth.getFullYear();
    this.holidayService.getHolidays(year).subscribe({
      next: (result) => {
        this.holidays = Object.fromEntries(
          result.holidays.map((item) => [item.date, item.name])
        );
        this.buildCalendar();
      },
      error: () => {
        this.holidays = {};
        this.buildCalendar();
      },
    });
  }

  private dateKey(date: Date): string {
    const month = String(date.getMonth() + 1).padStart(2, "0");
    const day = String(date.getDate()).padStart(2, "0");
    return `${date.getFullYear()}-${month}-${day}`;
  }

  monthLabel(): string {
    return this.calendarMonth.toLocaleDateString("fr-FR", {
      month: "long",
      year: "numeric",
    });
  }

  private buildCalendar(): void {
    const year = this.calendarMonth.getFullYear();
    const month = this.calendarMonth.getMonth();
    const first = new Date(year, month, 1);
    const last = new Date(year, month + 1, 0);
    const counts = new Map<string, number>();

    this.rendezVous.forEach((item) => {
      const d = new Date(item.dateTime);
      if (d.getFullYear() === year && d.getMonth() === month) {
        const key = this.dateKey(d);
        counts.set(key, (counts.get(key) || 0) + 1);
      }
    });

    const cells: Array<{ date: Date; count: number; isHoliday: boolean; holidayName: string | null }> = [];
    for (let day = first.getDate(); day <= last.getDate(); day += 1) {
      const date = new Date(year, month, day);
      const key = this.dateKey(date);
      const holidayName = this.holidays[key] || null;
      cells.push({
        date,
        count: counts.get(key) || 0,
        isHoliday: !!holidayName,
        holidayName,
      });
    }
    this.calendarCells = cells;
  }
}
