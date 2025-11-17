// Custom Checkbox component using Chakra UI

import { Checkbox, SimpleGrid } from "@chakra-ui/react"

export const MyCheckbox = ({ options, selected, setSelected, column }) => {
	// If option is checked, add to selected array; if unchecked, remove from selected array

	const noneOption = options.find((option) => option.code.toLowerCase() === "none")
	const noneOptionId = noneOption ? noneOption.id : null

	const handleCheckedChange = (id, checked) => {
		if (id === noneOptionId && checked) {
			setSelected([noneOptionId])
			return
		}

		if (id !== noneOptionId && checked) {
			setSelected((prev) => {
				const newSelection = [...prev, id]
				// Filter out the 'None' option's id if it exists
				return newSelection.filter((selectedId) => selectedId !== noneOptionId)
			})
			return
		}

		if (!checked) {
			setSelected((prev) => (checked ? [...prev, id] : prev.filter((x) => x !== id)))
		}
	}

	return (
		// Predefine a group of checkboxes with a grid layout
		<SimpleGrid columns={column} gap={2} mt={2}>
			{options.map((option) => (
				<Checkbox.Root
					key={option.id}
					value={option.id}
					checked={selected.includes(option.id)}
					onCheckedChange={(e) => handleCheckedChange(option.id, !!e.checked)}
				>
					<Checkbox.HiddenInput />
					<Checkbox.Control />
					<Checkbox.Label>{option.label}</Checkbox.Label>
				</Checkbox.Root>
			))}
		</SimpleGrid>
	)
}
