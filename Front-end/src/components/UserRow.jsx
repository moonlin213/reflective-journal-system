import { useState } from "react"
import { Table, ButtonGroup } from "@chakra-ui/react"
import { MyButton } from "./Button"
import { Roles } from "../constants/Roles"
import { MyDialog } from "./Dialog"
import { MySelect } from "./Select"

export const UserRow = ({ user, onDelete, onEdit }) => {
    const [isEdit, setIsEdit] = useState(false)
    const [currentRole, setCurrentRole] = useState(user.role)

    const roleCollections = Object.values(Roles)

    return (
        <Table.Row>
            <Table.Cell>{user.display_name}</Table.Cell>
            <Table.Cell>
                {isEdit ? (
                    <MySelect
                        options={roleCollections}
                        value={currentRole}
                        onChange={(newRole) => setCurrentRole(newRole)}
                        onCancel={(e) => {
                                    if (e.target.closest(".save-button")) return
                                    else { setIsEdit(false)}
                                }}/>
                ) : (
                    user.role
                )}
            </Table.Cell>
            <Table.Cell>
                <ButtonGroup spacing={4}>
                    {user.role !== Roles.CONVENOR && (
                        isEdit ? (
                            <MyButton className="save-button" variant="outline" onClick={() => {
                                onEdit(user, currentRole)
                                setIsEdit(false)}}>
                                    Save
                            </MyButton>
                            ) : (
                            <MyButton variant="outline" onClick={() => setIsEdit(true)}>
                                    Edit Role
                            </MyButton>
                        )
                    )}
                    <MyDialog
                        title="Warning"
                        mainContent={`Are you sure you want to delete user ${user.display_name}? This action cannot be undone.`}
                        confirmText="Delete"
                        onConfirm={() => onDelete(user)}
                        firstTrigger={<MyButton variant="solid" colorPalette="red">Delete User</MyButton>}
                        color="red"
                    >
                    </MyDialog>
                </ButtonGroup>
            </Table.Cell>
        </Table.Row>
    )
}