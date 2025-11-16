// Custom Checkbox component using Chakra UI

import { Checkbox, CheckboxGroup, SimpleGrid } from "@chakra-ui/react"

export const MyCheckbox = ({ options, selected, setSelected, column }) => {
	// If option is checked, add to selected array; if unchecked, remove from selected array
	const handleCheckedChange = (id, checked) => {
		setSelected((prev) => (checked ? [...prev, id] : prev.filter((x) => x !== id)))
	}

	return (
		// Predefine a group of checkboxes with a grid layout
		<CheckboxGroup>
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
		</CheckboxGroup>
	)
}
