// Custom Dialog component using Chakra UI

import { Dialog, CloseButton, Portal, ButtonGroup } from "@chakra-ui/react"
import { MyButton } from "./Button"

export const MyDialog = ({
	title,
	mainContent,
	confirmText,
	onConfirm,
	firstTrigger,
	SecondTrigger,
	color,
	isOpen,
	onClose,
}) => {
	return (
		// Dialog component with both triggers and confirm/cancel actions
		// with customizable title, content, and colors
		<Dialog.Root
			open={isOpen}
			onOpenChange={(value) => {
				if (!value) onClose()
			}}
		>
			<ButtonGroup gap={8} my={8} justify="center">
				<Dialog.Trigger asChild>{firstTrigger}</Dialog.Trigger>
				{SecondTrigger && <Dialog.Trigger asChild>{SecondTrigger}</Dialog.Trigger>}
			</ButtonGroup>
			<Portal>
				<Dialog.Backdrop />
				<Dialog.Positioner>
					<Dialog.Content>
						<Dialog.Header>
							<Dialog.Title color={color}>{title}</Dialog.Title>
						</Dialog.Header>
						<Dialog.Body>{mainContent}</Dialog.Body>
						<Dialog.Footer>
							<Dialog.ActionTrigger asChild>
								<MyButton variant="outline" onClick={onClose}>
									Cancel
								</MyButton>
							</Dialog.ActionTrigger>
							<MyButton colorPalette={color} onClick={onConfirm}>
								{confirmText}
							</MyButton>
						</Dialog.Footer>
						<Dialog.CloseTrigger asChild>
							<CloseButton onClick={onClose} />
						</Dialog.CloseTrigger>
					</Dialog.Content>
				</Dialog.Positioner>
			</Portal>
		</Dialog.Root>
	)
}
