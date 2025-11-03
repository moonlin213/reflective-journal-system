import { Dialog, CloseButton, Portal, ButtonGroup } from "@chakra-ui/react";
import { MyButton } from "./Button";

export const MyDialog = ({ title, mainContent, confirmText, onConfirm, firstTrigger, SecondTrigger, color }) => {
  return (
    <Dialog.Root>
        <ButtonGroup spacing={4}>
            <Dialog.Trigger asChild>
                {firstTrigger}
            </Dialog.Trigger>
            {SecondTrigger && (
                <Dialog.Trigger asChild>
                    {SecondTrigger}
                </Dialog.Trigger>
            )}
        </ButtonGroup>
        <Portal>
            <Dialog.Backdrop />
            <Dialog.Positioner>
                <Dialog.Content>
                    <Dialog.Header>
                        <Dialog.Title color={color}>{title}</Dialog.Title>
                    </Dialog.Header>
                    <Dialog.Body>
                        {mainContent}
                    </Dialog.Body>
                    <Dialog.Footer>
                        <Dialog.ActionTrigger asChild>
                            <MyButton variant="outline">
                                Cancel
                            </MyButton>
                        </Dialog.ActionTrigger>
                        <MyButton colorPalette={color} onClick={onConfirm}>
                            {confirmText}
                        </MyButton>
                    </Dialog.Footer>
                    <Dialog.CloseTrigger asChild>
                        <CloseButton />
                    </Dialog.CloseTrigger>
                </Dialog.Content>
            </Dialog.Positioner>
        </Portal>
    </Dialog.Root>
  )
}