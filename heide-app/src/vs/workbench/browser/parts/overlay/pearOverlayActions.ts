/* eslint-disable header/header */

import {
	registerAction2,
	Action2,
} from "../../../../platform/actions/common/actions.js";
import { ServicesAccessor } from "../../../../platform/instantiation/common/instantiation.js";
import { IPearOverlayService } from "./pearOverlayService.js";
import { KeyCode, KeyMod } from "../../../../base/common/keyCodes.js";
import { IStorageService } from "../../../../platform/storage/common/storage.js";
import { PEARAI_FIRST_LAUNCH_KEY } from "./common.js";
import {
	INotificationService,
	Severity,
} from "../../../../platform/notification/common/notification.js";
import { ICommandService } from "../../../../platform/commands/common/commands.js";
// import { HEIDEVisibleContext } from "../../../common/contextkeys.js";

export class ClosePearOverlayAction extends Action2 {
	static readonly ID = "workbench.action.closeHEIDE";

	constructor() {
		super({
			id: ClosePearOverlayAction.ID,
			title: { value: "Close HEIDE Popup", original: "Close HEIDE Popup" },
			f1: true,
			keybinding: {
				weight: 200,
				primary: KeyCode.Escape,
				// when: HEIDEVisibleContext.negate(),
			},
		});
	}

	run(accessor: ServicesAccessor): void {
		const heideOverlayService = accessor.get(IPearOverlayService);
		heideOverlayService.hide();
	}
}

export class TogglePearOverlayAction extends Action2 {
	static readonly ID = "workbench.action.toggleHEIDE";

	constructor() {
		super({
			id: TogglePearOverlayAction.ID,
			title: {
				value: "Toggle HEIDE Popup",
				original: "Toggle HEIDE Popup",
			},
			f1: true,
			keybinding: {
				weight: 200,
				primary: KeyMod.CtrlCmd | KeyCode.KeyE,
			},
		});
	}

	run(accessor: ServicesAccessor): void {
		const heideOverlayService = accessor.get(IPearOverlayService);
		heideOverlayService.toggle();
	}
}

export class MarkHEIDEFirstLaunchCompleteAction extends Action2 {
	static readonly ID = "workbench.action.markHEIDEFirstLaunchComplete";

	constructor() {
		super({
			id: MarkHEIDEFirstLaunchCompleteAction.ID,
			title: {
				value: "Mark HEIDE First Launch Key Complete",
				original: "Mark HEIDE First Launch Key Complete",
			},
			f1: true,
		});
	}

	run(accessor: ServicesAccessor): void {
		const storageService = accessor.get(IStorageService);
		storageService.store(PEARAI_FIRST_LAUNCH_KEY, true, 0, 0);
		// const notificationService = accessor.get(INotificationService);
		// const commandService = accessor.get(ICommandService);  // Get command service early
		// notificationService.notify({
		// 	severity: Severity.Info,
		// 	message: 'Successfully marked HEIDE first launch Key complete',
		// 	actions: {
		// 		primary: [{
		// 			id: 'reloadWindow',
		// 			label: 'Reload Window',
		// 			tooltip: 'Reload Window',
		// 			class: '',
		// 			enabled: true,
		// 			run: () => {
		// 				commandService.executeCommand('workbench.action.reloadWindow');
		// 			}
		// 		}]
		// 	}
		// });
	}
}

export class ResetHEIDEFirstLaunchKeyAction extends Action2 {
	static readonly ID = "workbench.action.resetHEIDEFirstLaunchKey";

	constructor() {
		super({
			id: ResetHEIDEFirstLaunchKeyAction.ID,
			title: {
				value: "Reset HEIDE First Launch Key",
				original: "Reset HEIDE First Launch Key",
			},
			f1: true,
		});
	}

	run(accessor: ServicesAccessor): void {
		const storageService = accessor.get(IStorageService);
		const notificationService = accessor.get(INotificationService);
		const commandService = accessor.get(ICommandService); // Get command service early

		storageService.store(PEARAI_FIRST_LAUNCH_KEY, false, 0, 0);
		notificationService.notify({
			severity: Severity.Info,
			message: "Successfully reset HEIDE first launch Key",
			actions: {
				primary: [
					{
						id: "reloadWindow",
						label: "Reload Window",
						tooltip: "Reload Window",
						class: "",
						enabled: true,
						run: () => {
							commandService.executeCommand("workbench.action.reloadWindow");
						},
					},
				],
			},
		});
	}
}

export class IsHEIDEFirstLaunchAction extends Action2 {
	static readonly ID = "workbench.action.isHEIDEFirstLaunch";

	constructor() {
		super({
			id: IsHEIDEFirstLaunchAction.ID,
			title: {
				value: "Is HEIDE First Launch",
				original: "Is HEIDE First Launch",
			},
			f1: true,
		});
	}

	run(accessor: ServicesAccessor): boolean | undefined {
		const storageService = accessor.get(IStorageService);
		return !storageService.getBoolean(PEARAI_FIRST_LAUNCH_KEY, 0);
	}
}

registerAction2(TogglePearOverlayAction);
registerAction2(ClosePearOverlayAction);

registerAction2(MarkHEIDEFirstLaunchCompleteAction);
registerAction2(ResetHEIDEFirstLaunchKeyAction);
registerAction2(IsHEIDEFirstLaunchAction);
