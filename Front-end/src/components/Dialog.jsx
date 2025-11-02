import { Dialog, CloseButton, Portal } from "@chakra-ui/react";
import { MyButton } from "./Button";

export const MyDialog = ({ mainContent, confirmText, onConfirm, children }) => {
  return (
    <Dialog.Root>
        <Dialog.Trigger asChild>
            {children}
        </Dialog.Trigger>
        <Portal>
            <Dialog.Backdrop />
            <Dialog.Positioner>
                <Dialog.Content>
                    <Dialog.Header>
                        <Dialog.Title>Warning</Dialog.Title>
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
                        <MyButton colorPalette="red" onClick={onConfirm}>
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