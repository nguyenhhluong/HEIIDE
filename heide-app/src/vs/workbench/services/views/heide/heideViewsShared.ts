export type HEIDEView = 'chat' | 'agent' | 'search' | 'memory';

export const HEIDEChatExtensionId = 'workbench.view.extension.heideChat';
export const HEIDESearchExtensionId = 'workbench.view.extension.heideSearch';
export const HEIDEMemoryExtensionId = 'workbench.view.extension.heideMemory';
export const HEIDERooExtensionId = 'workbench.view.extension.heide-roo-cline';

export const PEARAI_VIEWS = {
  chat: HEIDEChatExtensionId,
  agent: HEIDERooExtensionId,
  search: HEIDESearchExtensionId,
  memory: HEIDEMemoryExtensionId
} as const;

export const auxiliaryBarAllowedViewContainerIDs = ['workbench.view.extension.heide', 'workbench.view.extension.heide-roo-cline', 'workbench.views.service.auxiliarybar'];
// auxiliary bar here is needed because additional views created by our integrations look like: workbench.views.service.auxiliarybar.c01af9cf-6360-4e6a-a725-4dfd9832755c
